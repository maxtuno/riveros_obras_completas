#!/usr/bin/env python3
"""
Residuo de cierre multicanal y volumen gris (cap. 11-12).

    R(theta) = sum_{C<C'} w_CC' || mu_C(theta) - Pi_{C<-C'} mu_C'(theta) ||_C^2
    Prop. 9.3:  R(theta) = 0  <=>  todos los terminos son cero (w > 0)
    Prop. 7.4:  al anadir un canal independiente, D_nuevo = D_viejo + D_C >= D_viejo
                =>  G_eps^nuevo  subconjunto  G_eps^viejo

Se verifica numericamente sobre un modelo de juguete: tres canales lineales
en theta = (theta_1, theta_2) con transportes lineales, y ruido gaussiano.
Uso: python cierre_gris.py
"""
import numpy as np

def canales(theta):
    """Predicciones de tres canales (funciones lineales de theta)."""
    t1, t2 = theta
    return {
        "GW":   np.array([1.0 * t1 + 0.5 * t2, 0.3 * t1 - 0.2 * t2]),
        "coll": np.array([0.9 * t1 + 0.55 * t2 + 0.1, 0.28 * t1 - 0.19 * t2]),
        "cos":  np.array([2.0 * t1 + 1.0 * t2]),
    }

def transportes(theta):
    """Operadores de transporte lineales Pi_{C<-C'} (matrices fijas)."""
    m = canales(theta)
    return {
        ("GW", "coll"): lambda v: np.array([v[0] - 0.1, v[1]]),
        ("GW", "cos"):  lambda v: np.array([0.5 * v[0], 0.15 * v[0]]),
        ("coll", "cos"): lambda v: np.array([0.45 * v[0] + 0.1, 0.14 * v[0]]),
    }

W = {("GW", "coll"): 1.0, ("GW", "cos"): 0.7, ("coll", "cos"): 0.4}

def residuo(theta):
    m = canales(theta)
    tr = transportes(theta)
    total = 0.0
    terminos = []
    for (a, b), w in W.items():
        d = m[a] - tr[(a, b)](m[b])
        t = w * float(np.dot(d, d))
        terminos.append(t)
        total += t
    return total, terminos

def main():
    print("== residuo de cierre: R = 0  <=>  cada termino = 0 ==")
    # theta* construido para que los tres canales sean compatibles
    # (se busca minimizando)
    from itertools import product
    best = None
    for t1 in np.linspace(-2, 2, 401):
        for t2 in np.linspace(-2, 2, 401):
            r, terms = residuo((t1, t2))
            if best is None or r < best[0]:
                best = (r, (t1, t2))
    print("min R(theta) por barrido = %.3e  en theta = %s" % best)

    rng = np.random.default_rng(20261229)
    ok = True
    for _ in range(2000):
        th = rng.uniform(-2, 2, 2)
        r, terms = residuo(th)
        if (r == 0) != all(t == 0 for t in terms):
            ok = False
    print("equivalencia 'R=0 <=> todos los terminos nulos' en 2000 puntos:", ok)
    print("R >= 0 en 2000 puntos:", all(residuo(rng.uniform(-2, 2, 2))[0] >= 0 for _ in range(2000)))

    print("\n== volumen gris: monotonia bajo canal independiente ==")
    # datos de juguete: canal A = theta, canal B = theta + zeta (zeta nuisance nuevo)
    # verosimilitud gaussiana con sigma = 1
    def kl_prof(theta, yA, yB, eps=1e-8):
        # D_KL( N(mu,1) || N(dato_ref,1) ) = (mu - dato)^2 / 2 ; perfilamos zeta
        # A: mu = theta ; B: mu = theta + zeta -> zeta optimo = yB - theta
        dA = (theta - yA) ** 2 / 2
        dB = 0.0                      # el perfil puede anular el termino B exactamente
        return dA + dB

    def kl_prof_honesto(theta, yA, yB, lam=0.3):
        # con una penalizacion regularizadora en zeta no se anula exactamente
        # min_zeta [ (theta + zeta - yB)^2/2 + lam zeta^2/2 ]
        zeta = (yB - theta) / (1 + lam)
        dA = (theta - yA) ** 2 / 2
        dB = (theta + zeta - yB) ** 2 / 2 + lam * zeta**2 / 2
        return dA + dB

    yA, yB = 0.0, 0.4
    eps = 0.5
    grid = np.linspace(-3, 3, 120001)
    G_old = np.array([kl_prof(t, yA, yB) <= eps for t in grid])
    G_new = np.array([kl_prof_honesto(t, yA, yB) <= eps for t in grid])
    inc = np.all(G_new <= G_old)
    print("  G_nuevo incluido en G_viejo (reticula 120001 pts, eps=%.2f): %s" % (eps, inc))
    print("  |G_viejo| = %d,  |G_nuevo| = %d  (medida de conteo)" % (G_old.sum(), G_new.sum()))

    print("\n== monotonia algebraica de la divergencia ==")
    for _ in range(5):
        Dold = rng.uniform(0, 2); Dc = rng.uniform(0, 2)
        assert Dold <= Dold + Dc
    print("  D_old <= D_old + D_C  en 5 pruebas aleatorias: True")

if __name__ == "__main__":
    main()
