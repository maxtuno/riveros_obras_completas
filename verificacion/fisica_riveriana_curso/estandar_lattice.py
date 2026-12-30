#!/usr/bin/env python3
"""
Red (ap. H, grupo B): del indice 1D a la red y a los cubits de Majorana.

Convencion del curso: Q = d/dy + M(y)  (cap. 5), de modo que el modo cero
normalizable es  cosh^{-m/kappa}.

(1) Duplicacion de Nielsen-Ninomiya en 1D.  El simbolo del operador de Dirac
    con derivada centrada y termino de Wilson es

        s(ka) = i sin(ka)/a + m + (r/a)(1 - cos ka).

    Las dos "especies" de la red son k = 0 y k = pi; sus masas son
        m(0) = m,   m(pi) = m + 2r/a.
    Para r = 0 ambas valen m (dos fermiones degenerados: duplicacion).
    Para r > 0 el duplicado adquiere masa 2r/a y sale del infrarrojo.

(2) El kink de masa en la red: Q_a = D_a + M_n con M_n = m tanh(n a/xi).
    Se cuenta el numero de valores singulares nulos y se mide el perfil
    frente a  cosh^{-m/kappa}.  Un solo modo cero para toda a ensayada.

(3) Cadena de Kitaev (el MISMO operador en variables de Majorana):
    para  |mu| < 2t  hay DOS modos de energia cero, en extremos opuestos.

    H = sum_j [ -t (c_j^dag c_{j+1} + h.c.) + Delta (c_j c_{j+1} + h.c.) ]
        - mu sum_j ( c_j^dag c_j - 1/2 )
    BdG:  A_ij = -t(delta_{i,i+1}+delta_{i+1,i}) - mu delta_ij,
          B_ij = Delta (delta_{i+1,i} - delta_{i,i+1}).

Uso: python estandar_lattice.py
"""
import numpy as np

# ------------------------------------------------------------------ (1)
def simbolo(ka, a, m, r=0.0):
    return 1j * np.sin(ka) / a + m + r * (1.0 - np.cos(ka)) / a

def ceros(m, a=0.1, r=0.0, M=7200):
    """Ceros exactos del simbolo en la red de momentos que contiene 0 y pi."""
    ka = 2 * np.pi * np.arange(M) / M
    v = np.abs(simbolo(ka, a, m, r))
    return [(ka[i], v[i]) for i in range(M) if v[i] < 1e-10]

# ------------------------------------------------------------------ (2)
def kink_lattice(a, m=1.0, xi=1.0, L=30.0, r=0.0):
    N = int(2 * L / a) + 1
    y = -L + np.arange(N) * a
    Ml = m * np.tanh(y / xi)
    Q = np.zeros((N, N))
    for i in range(N):
        Q[i, i] = Ml[i] + r / a
        if i + 1 < N:
            Q[i, i + 1] += 1.0 / (2 * a) - r / (2 * a)
            Q[i + 1, i] += -1.0 / (2 * a) - r / (2 * a)
    U, s, Vt = np.linalg.svd(Q)
    return y, a, s, Vt[-1]

# ------------------------------------------------------------------ (3)
def kitaev(N, t, mu, delta):
    A = np.zeros((N, N)); B = np.zeros((N, N))
    for i in range(N - 1):
        A[i, i + 1] = -t; A[i + 1, i] = -t
        B[i, i + 1] = delta; B[i + 1, i] = -delta
    np.fill_diagonal(A, -mu)
    M = np.block([[A, B], [-B, -A]])
    ev, V = np.linalg.eig(M)
    return ev, V

def main():
    a = 0.1
    print("=== (1) duplicacion en la red (a = %.2f) ===" % a)
    print("   %6s %6s %14s %14s %10s"
          % ("m", "r", "m(ka=0)", "m(ka=pi)", "n_ceros"))
    for (m, r) in [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0)]:
        m0 = np.real(simbolo(0.0, a, m, r))
        mpi = np.real(simbolo(np.pi, a, m, r))
        print("   %6.1f %6.1f %14.4f %14.4f %10d"
              % (m, r, m0, mpi, len(ceros(m, a, r))))
    print("   m(pi) = m + 2r/a  =>  el duplicado pesa 2r/a = %.1f con r=1" % (2.0 / a))

    print("\n=== (2) kink en la red: un solo modo cero ===")
    print("   %8s %6s %13s %9s %14s" % ("a", "N", "s_min", "n_ceros", "|solape|"))
    m = 1.0
    for a in (0.4, 0.2, 0.1, 0.05, 0.025):
        y, a, s, v = kink_lattice(a, m=m, xi=1.0)
        ncero = int(np.sum(s < 1e-8))
        ref = np.cosh(y) ** (-m)
        ref = ref / np.linalg.norm(ref)
        v = v / np.linalg.norm(v)
        print("   %8.4f %6d %13.3e %9d %14.8f"
              % (a, len(y), s[-1], ncero, abs(np.dot(v, ref))))

    print("\n=== (3) cadena de Kitaev (N = 60, t = 1, Delta = 0.8) ===")
    print("   %7s %24s %s" % ("mu", "|E| de los dos menores", "fase"))
    for mu in (-3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.5, 2.0, 2.5, 3.0):
        ev, V = kitaev(60, 1.0, mu, 0.8)
        e = np.sort(np.abs(ev))[:2]
        fase = "topologica" if abs(mu) < 2.0 else "trivial"
        print("   %7.2f %24s %s" % (mu, np.array2string(e, precision=6), fase))

    N = 60
    ev, V = kitaev(N, 1.0, 0.5, 0.8)
    idx = np.argsort(np.abs(ev))[:2]
    print("\n   localizacion de los dos modos cero (mu = 0.5):")
    for k, j in enumerate(idx):
        v = V[:, j].real
        dens = v[:N] ** 2 + v[N:] ** 2
        dens = dens / dens.sum()
        print("     modo %d: fraccion izquierda = %.6f, derecha = %.6f"
              % (k, dens[:N // 2].sum(), dens[N // 2:].sum()))
    print("   Dos modos de Majorana en extremos opuestos => un cubit topologico.")

if __name__ == "__main__":
    main()
