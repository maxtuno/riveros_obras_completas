#!/usr/bin/env python3
"""
Indice del operador de Dirac 1D con masa dependiente de la posicion (cap. 5).

    Q  =  d/dy + M(y),     Q^dag = -d/dy + M(y),     M(y) = m tanh(kappa y)

Predicciones del tratado:
    (i)   Ker Q = span{psi_0},  psi_0 = C cosh(kappa y)^{-m/kappa}, normalizable
          si y solo si m_- < 0 < m_+ (aqui m_+ = +m, m_- = -m);
    (ii)  la solucion formal de Q^dag psi = 0, cosh(kappa y)^{+m/kappa}, NO es
          normalizable: no hay modo cero de la quiralidad opuesta;
    (iii) ind Q = dim Ker Q - dim Ker Q^dag = (1/2)(sgn m_+ - sgn m_-) = +1;
    (iv)  interpretacion de Callias: el indice es no nulo exactamente cuando
          M cambia de signo entre los dos extremos asintoticos.  Se verifica con
          la familia M_s(y) = tanh(y) + s: hay modo cero (sigma_min ~ 0) si y
          solo si |s| < 1.

NOTA METODOLOGICA (por que no se "cuenta el indice" con un SVD cuadrado):
en una matriz CUADRADA finita el indice es siempre 0 (rango-nulidad:
dim Ker A = dim Ker A^T). El indice de Fredholm es un fenomeno de dimension
infinita que aqui se manifiesta como la existencia de un modo ligado L^2.
Uso: python dirac_indice.py
"""
import numpy as np

Y, N = 40.0, 2001

def derivada(y):
    n = len(y); h = y[1] - y[0]
    D = np.zeros((n, n)); i = np.arange(n)
    D[i, (i + 1) % n] = 1.0 / (2 * h)
    D[i, (i - 1) % n] = -1.0 / (2 * h)
    return D, h

def main():
    y = np.linspace(-Y, Y, N)
    D, h = derivada(y)
    m, kappa = 1.0, 1.0
    M = m * np.tanh(kappa * y)
    Q = D + np.diag(M)

    psi0 = np.cosh(kappa * y) ** (-m / kappa)
    phi0 = np.cosh(kappa * y) ** (+m / kappa)

    # (i) residuo de Q psi_0 = 0, medido en el interior (lejos de los extremos)
    interior = slice(200, -200)
    res = np.linalg.norm((Q @ psi0)[interior]) / np.linalg.norm(psi0[interior])
    print("||Q psi_0|| / ||psi_0||  (interior, h = %.4f)  = %.3e" % (h, res))

    # normalizabilidad: norma L2 en cajas crecientes
    print("\nnormalizabilidad en cajas [-Y, Y] (m = kappa = 1):")
    print("%6s %18s %22s" % ("Y", "||psi_0||^2", "||phi_0||^2"))
    for Yc in (5., 10., 20., 40., 80.):
        yc = np.linspace(-Yc, Yc, max(2001, int(40 * Yc) + 1))
        hc = yc[1] - yc[0]
        a = np.cosh(yc) ** (-1.0); b = np.cosh(yc) ** (+1.0)
        print("%6.1f %18.6f %22.6e" % (Yc, hc * np.sum(a**2), hc * np.sum(b**2)))
    print("  (limite exacto de ||psi_0||^2:  int sech^2 = 2)")

    # (ii) verificacion de Callias: familia M_s(y) = tanh(y) + s
    print("\nflujo espectral: sigma_min de Q_s con M_s = tanh(y) + s")
    print("%5s %9s %9s %9s %9s %9s %9s %9s"
          % ("Y", "s=-1.5", "-0.99", "-0.5", "0.0", "+0.5", "+0.99", "+1.5"))
    for Yc in (10, 20, 30):
        yc = np.linspace(-Yc, Yc, int(20 * Yc) + 1)
        Dc, hc = derivada(yc)
        fila = []
        for s in (-1.5, -0.99, -0.5, 0.0, 0.5, 0.99, 1.5):
            Qs = Dc + np.diag(np.tanh(yc) + s)
            keep = np.arange(1, len(yc) - 1)
            fila.append(np.linalg.svd(Qs[np.ix_(keep, keep)], compute_uv=False)[-1])
        print("%5d " % Yc + " ".join("%9.2e" % v for v in fila))
    print("  signos asintoticos m_+ = 1+s, m_- = s-1:")
    print("  hay modo cero si y solo si |s| < 1")

    # (iii) tabla de signos de la formula de indice
    print("\nformula ind = (1/2)(sgn m_+ - sgn m_-):")
    sgn = lambda x: (x > 0) - (x < 0)
    for (mm, mp) in [(-1, 1), (1, -1), (1, 1), (-1, -1)]:
        print("   m_- = %+d, m_+ = %+d   ->   ind = %+d" % (mm, mp, (sgn(mp) - sgn(mm)) // 2))

if __name__ == "__main__":
    main()
