#!/usr/bin/env python3
"""
Espectro del operador normal L_perp alrededor del kink de phi^4.

Modelo (cap. 4 del curso):
    U(phi) = (lambda/2) (v^2 - phi^2)^2,  W'(phi) = sqrt(lambda) (v^2 - phi^2)
    Phi_*(y) = v tanh(kappa y),  kappa = sqrt(lambda) v
    L_perp = -d^2/dy^2 + U''(Phi_*) = -d^2/dy^2 + 4 kappa^2 - 6 kappa^2 sech^2(kappa y)

Prediccion exacta (Poschl-Teller, l = 2):
    m_0^2 = 0          (modo traslacional, u_0 ~ sech^2(kappa y))
    m_1^2 = 3 kappa^2
    continuo desde 4 kappa^2 (= U''(+-v), la masa asintotica)

Verificacion: diferencias finitas de 2o orden + eigh.
Uso:  python kink_espectro.py
"""
import numpy as np

KAPPA = 1.0
Y = 30.0
N = 4001

def L_matrix(N, Y, kappa):
    y = np.linspace(-Y, Y, N)
    h = y[1] - y[0]
    diag = 4 * kappa**2 - 6 * kappa**2 / np.cosh(kappa * y)**2
    A = np.zeros((N, N))
    idx = np.arange(N)
    A[idx, idx] = 2.0 / h**2 + diag
    A[idx[:-1], idx[1:]] = -1.0 / h**2
    A[idx[1:], idx[:-1]] = -1.0 / h**2
    return y, h, A

def main():
    y, h, A = L_matrix(N, Y, KAPPA)
    w = np.linalg.eigvalsh(A)
    # descartar los dos ultimos autovalores (contaminados por la caja)
    print("h =", h, " N =", N, " Y =", Y, " kappa =", KAPPA)
    print("autovalores mas bajos de L_perp (en unidades de kappa^2):")
    for i in range(6):
        print("   n=%d  m^2 = %12.6f   (teorico: %s)" % (i, w[i], {0: "0", 1: "3", }.get(i, ">= 4")))

    # modo traslacional: comparar autovector con sech^2
    vals, vecs = np.linalg.eigh(A)
    u0 = vecs[:, 0]
    u0 = u0 / np.sqrt(h * np.sum(u0**2))        # normalizacion L2
    ref = 1.0 / np.cosh(KAPPA * y)**2
    ref = ref / np.sqrt(h * np.sum(ref**2))
    solape = abs(np.dot(u0, ref) * h)
    print("  solape |<u0, sech^2>| =", round(solape, 10))

    # energia de la pared (densidad integrada): E = int (1/2 Phi'^2 + U) dy
    # con Phi_* = v tanh : E = (4/3) kappa^3 / lambda  (con v = kappa/sqrt(lambda))
    # aqui lambda = 1, v = 1 => E = 4/3
    kappa = KAPPA
    Phi = np.tanh(kappa * y)
    dPhi = kappa / np.cosh(kappa * y)**2
    U = 0.5 * (1 - Phi**2)**2
    E = np.trapezoid(0.5 * dPhi**2 + U, y)
    print("  energia de la pared (lambda=1, v=1): E =", round(E, 6), " teorico 4/3 =", round(4/3, 6))

if __name__ == "__main__":
    main()
