#!/usr/bin/env python3
"""
Fisica estandar con la maquinaria del curso (ap. H, grupo A: mecanica cuantica).

Se comprueba que la factorizacion supersimetrica del cap. 4 NO es una
herramienta exotica: reproduce el oscilador armonico, los operadores de
creacion/aniquilacion y los operadores de forma de su(2).

(1) Oscilador armonico en unidades hbar = m = omega = 1:
      H_mas = (1/2)(-d^2/dx^2 + x^2) - 1/2 = Q Q^dag   con Q = (d/dx + x)/sqrt(2)
      E_n = n   (n = 0,1,2,3,4)
      a = (x + d/dx)/sqrt(2)  =>  [a, a^dag] = 1  (comprobado discretamente)

(2) Poschl-Teller:  H_l = -d^2/dz^2 - l(l+1) sech^2 z / (con el +2 de forma)
      autovalores = -(l-n)^2, n=0..l-1.  Comprobado para l = 1,2,3,4.

(3) Oscilador armonico por Rayleigh-Ritz con la base gaussiana
      {x^j e^{-x^2/2}}, j = 0..4: autovalores exactos 1,3,5,7,9.

(4) Oscilador cuartico V = x^4: WKB  E_n ~ [3 pi/2 (n+1/2)]^{4/3}
      frente a la diagonalizacion exacta en diferencia finitas.

Uso: python estandar_qm.py
"""
import numpy as np

# ---------------------------------------------------------------- (1) oscilador
def ho_espectro(N=4001, L=12.0):
    x = np.linspace(-L, L, N)
    h = x[1] - x[0]
    # H = (1/2)(-d2 + x^2)  ->  E_n = n + 1/2
    diag = 1.0 / h**2 + 0.5 * x**2
    A = np.diag(diag)
    A += np.diag(-0.5 / h**2 * np.ones(N - 1), 1)
    A += np.diag(-0.5 / h**2 * np.ones(N - 1), -1)
    w = np.linalg.eigvalsh(A)
    return x, h, w[:8]

def conmutador_a(x, h, N):
    """a = (x + d/dx)/sqrt(2) ; se comprueba [a,a^dag] = 1 sobre phi_0.

    Derivada de 4o orden (central): error O(h^4) en vez de O(h^2).
    """
    D = np.zeros((N, N))
    i = np.arange(N)
    D[i, (i + 1) % N] = 8.0 / (12 * h)
    D[i, (i - 1) % N] = -8.0 / (12 * h)
    D[i, (i + 2) % N] = -1.0 / (12 * h)
    D[i, (i - 2) % N] = 1.0 / (12 * h)
    a = (np.diag(x) + D) / np.sqrt(2)
    ad = (np.diag(x) - D) / np.sqrt(2)
    phi0 = np.exp(-x**2 / 2.0) / np.pi**0.25
    return np.linalg.norm((a @ ad - ad @ a) @ phi0 - phi0)

# ------------------------------------------------------------ (2) Poschl-Teller
def pt_espectro(l, N=2001, L=12.0):
    z = np.linspace(-L, L, N)
    h = z[1] - z[0]
    V = -l * (l + 1) / np.cosh(z) ** 2
    A = np.diag(2.0 / h**2 + V)
    A += np.diag(-1.0 / h**2 * np.ones(N - 1), 1)
    A += np.diag(-1.0 / h**2 * np.ones(N - 1), -1)
    w = np.linalg.eigvalsh(A)
    return w[:l + 3]

# ------------------------------------------------------------ (3) Rayleigh-Ritz
def rayleigh_ritz_ho(nmax=5):
    """Rayleigh-Ritz con la base gaussiana {x^j e^{-x^2/2}}, j=0..nmax-1.

    H = -d2/dx2 + x^2 (autovalores exactos 1, 3, 5, 7, 9).
    Con g = x^j e^{-x^2/2}:
        H g = [-j(j-1) x^{j-2} + (2j+1) x^j] e^{-x^2/2}
    y con I(k) = int x^k e^{-x^2} dx = Gamma((k+1)/2):
        A_ij = -j(j-1) I(i+j-2) + (2j+1) I(i+j),   B_ij = I(i+j).
    """
    from math import gamma
    n = nmax
    def I(k):
        return gamma((k + 1) / 2.0) if k % 2 == 0 else 0.0
    B = np.zeros((n, n))
    A = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            B[i, j] = I(i + j)
            t1 = -j * (j - 1) * I(i + j - 2) if j >= 2 else 0.0
            A[i, j] = t1 + (2 * j + 1) * I(i + j)
    # problema generalizado A c = E B c, con B definida positiva:
    #   B = L L^T  =>  (L^{-1} A L^{-T}) (L^T c) = E (L^T c)
    from numpy.linalg import cholesky, solve, eigh
    L = cholesky(B)
    LiA = solve(L, A)
    M = solve(L, LiA.T).T          # = L^{-1} A L^{-T}
    return np.sort(np.linalg.eigvalsh(0.5 * (M + M.T)))

# ------------------------------------------------------------ (4) cuartico + WKB
def cuartico(N=4001, L=10.0):
    x = np.linspace(-L, L, N)
    h = x[1] - x[0]
    A = np.diag(2.0 / h**2 + x**4)
    A += np.diag(-1.0 / h**2 * np.ones(N - 1), 1)
    A += np.diag(-1.0 / h**2 * np.ones(N - 1), -1)
    w = np.linalg.eigvalsh(A)
    return w[:6]

def main():
    print("=== (1) oscilador armonico: E_n = n + 1/2 ===")
    x, h, w = ho_espectro()
    print("   N = %d, L = 12, h = %.5f" % (len(x), h))
    for n in range(6):
        print("   n=%d   E_num = %.8f   exacto = %.8f" % (n, w[n], n + 0.5))
    res = conmutador_a(x, h, len(x))
    print("   ||[a,a^dag] phi_0 - phi_0|| = %.3e" % res)

    print("\n=== (2) Poschl-Teller: autovalores -(l-n)^2 ===")
    for l in (1, 2, 3, 4):
        ww = pt_espectro(l)
        teo = [-(l - n) ** 2 for n in range(l)]
        print("   l=%d  num=%s" % (l, np.array2string(ww[:l], precision=5)))
        print("        teo=%s" % (teo,))

    print("\n=== (3) Rayleigh-Ritz con base gaussiana {x^j e^-x^2/2}, j=0..4 ===")
    print("   (H = -d2/dx2 + x^2, autovalores exactos 1,3,5,7,9)")
    rr = rayleigh_ritz_ho(5)
    print("   ", np.array2string(rr, precision=6))

    print("\n=== (4) oscilador cuartico V = x^4: exacto vs WKB ===")
    from math import gamma as G
    Cw = 0.5 * G(0.25) * G(1.5) / G(1.75)     # 2 int_0^1 sqrt(1-t^4) dt
    print("   constante WKB  C = 2 int_0^1 sqrt(1-t^4) dt = %.6f" % Cw)
    wc = cuartico()
    print("   %4s %14s %14s %10s" % ("n", "E_num", "E_WKB", "err.rel"))
    for n in range(5):
        ewkb = ((n + 0.5) * np.pi / Cw) ** (4.0 / 3.0)
        print("   %4d %14.6f %14.6f %10.3e" % (n, wc[n], ewkb, abs(wc[n] - ewkb) / wc[n]))

if __name__ == "__main__":
    main()
