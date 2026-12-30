#!/usr/bin/env python3
"""
Informacion cuantica y computacion cuantica (ap. H, grupo E).

(1) Informacion de Fisher cuantica (QFI) de estados puros:
        F_Q = 4 ( <d_theta psi|d_theta psi> - |<psi|d_theta psi>|^2 )
    calculada por fidelidad:  F_Q = 4 (1 - F( theta, theta+delta )) / delta^2.
      - estado producto de N cubits:  F_Q = N     (limite de Poisson)
      - estado GHZ de N cubits:       F_Q = N^2   (limite de Heisenberg)

(2) Cota de Cramer-Rao: con nu medidas, Var(theta) >= 1/(nu F_Q).
    Monte Carlo con la medicion optima (paridad):  P(theta) = cos^2(N theta/2),
    cuya informacion clasica es F_cl = N^2.

(3) Metrica de Bures de un cubit frente a la metrica de Fisher clasica
    (caso diagonal, Bernoulli):  d_B^2 = 1/4 d_theta^2/(theta(1-theta)).

(4) Condicion adiabatica de Landau-Zener: el "forcing lento" del teorema de
    seguimiento adiabatico (cap. 8) tiene su analogo cuantico en
        P_dia = exp( - pi Delta^2 / (2 v) ),   H = (vt/2) sigma_z + (Delta/2) sigma_x.
    Se integra la ecuacion de Schrodinger y se compara.

(5) Codigo de repeticion de 3 cubits:  p_L = 3 p^2 - 2 p^3  (mayoria).

Uso: python estandar_cuantica.py
"""
import numpy as np


# ---------------------------------------------------------------- (1)
def ghz(N):
    """( |0...0> + e^{iN theta}|1...1> )/sqrt(2) en base computacional."""
    d = 2 ** N
    psi = np.zeros(d, dtype=complex)
    psi[0] = 1.0
    psi[d - 1] = 1.0
    return psi / np.sqrt(2)

def fidelidad(psi, phi):
    return abs(np.vdot(psi, phi)) ** 2

def fq_ghz(N, theta=0.0, delta=1e-4):
    d = 2 ** N
    def estado(t):
        psi = np.zeros(d, dtype=complex)
        psi[0] = 1.0
        psi[d - 1] = np.exp(1j * N * t)
        return psi / np.sqrt(2)
    F = fidelidad(estado(theta), estado(theta + delta))
    return 4 * (1 - F) / delta**2

def fq_producto(N, theta=0.0, delta=1e-4):
    def estado(t):
        un = np.array([1.0, np.exp(1j * t)]) / np.sqrt(2)
        psi = un
        for _ in range(N - 1):
            psi = np.kron(psi, un)
        return psi
    F = fidelidad(estado(theta), estado(theta + delta))
    return 4 * (1 - F) / delta**2


# ---------------------------------------------------------------- (2)
def clamping(N, theta):
    """F_cl de la medicion de paridad con P(theta) = cos^2(N theta/2)."""
    dN = 0.5 * N * np.sin(N * theta)          # -dP/dtheta = (N/2) sin(N theta)
    P = np.cos(N * theta / 2) ** 2
    return dN**2 / (P * (1 - P))


# ---------------------------------------------------------------- (3)
def bures_diag(theta, delta):
    """d_B^2 = 2(1 - tr sqrt(sqrt rho sigma sqrt rho)) para rho=diag(theta,1-theta)."""
    r = np.array([theta, 1 - theta])
    s = np.array([theta + delta, 1 - theta - delta])
    return 2 * (1 - np.sum(np.sqrt(r * s)))


# ---------------------------------------------------------------- (4)
def landau_zener(Delta=1.0, v=0.5, T=None, dt=1e-3):
    if T is None:
        T = 40.0 / max(v, 0.05)
    n = int(2 * T / dt)
    sx = np.array([[0, 1], [1, 0]], dtype=complex)
    sz = np.array([[1, 0], [0, -1]], dtype=complex)
    # estado inicial: estado propio fundamental instantaneo en t = -T
    def H(t):
        return 0.5 * v * t * sz + 0.5 * Delta * sx
    ev, V = np.linalg.eigh(H(-T))
    psi = V[:, 0].astype(complex)
    for k in range(n):
        t = -T + k * dt
        # exp(-i H dt) por series de Taylor a orden 3 (H constante en el paso)
        Hm = H(t + 0.5 * dt)
        evp, Vp = np.linalg.eigh(Hm)
        U = Vp @ np.diag(np.exp(-1j * evp * dt)) @ Vp.conj().T
        psi = U @ psi
    ev, V = np.linalg.eigh(H(T))
    P_adia = abs(np.vdot(V[:, 0], psi)) ** 2
    return 1 - P_adia


def main():
    print("=== (1) QFI: producto vs GHZ ===")
    print("   %4s %14s %14s %14s %14s" % ("N", "FQ producto", "N", "FQ GHZ", "N^2"))
    for N in (1, 2, 4, 6, 8):
        print("   %4d %14.6f %14d %14.6f %14d"
              % (N, fq_producto(N), N, fq_ghz(N), N * N))

    print("\n=== (2) Cramer-Rao con la medicion optima (paridad) ===")
    N, theta = 4, 0.3
    Fcl = clamping(N, theta)
    print("   N=%d theta=%.2f  F_cl = %.6f   (N^2 = %d)" % (N, theta, Fcl, N * N))
    rng = np.random.default_rng(20261229)
    nu = 2000
    reps = 20000
    P = np.cos(N * theta / 2) ** 2
    estim = rng.binomial(nu, P, size=reps) / nu
    # estimador: p = cos^2(N t/2) -> t = (2/N) arccos(sqrt(p))
    th_hat = (2.0 / N) * np.arccos(np.sqrt(np.clip(estim, 0, 1)))
    var = np.var(th_hat)
    print("   nu=%d medidas, %d replicas: Var(theta_hat) = %.6e" % (nu, reps, var))
    print("   var * nu * F_cl = %.4f   (1 = saturacion de la cota)" % (var * nu * Fcl))

    print("\n=== (3) Bures (cubit diagonal) vs Fisher clasica ===")
    th = 0.3
    d = 1e-5
    dB2 = bures_diag(th, d)
    dF2 = d**2 / (th * (1 - th))
    print("   d_Bures^2/delta^2 = %.8f" % (dB2 / d**2))
    print("   d_Fisher^2/delta^2 = %.8f" % (dF2 / d**2))
    print("   cociente (Bures/Fisher) = %.8f  (1/4 = %.8f)"
          % (dB2 / d**2 / (dF2 / d**2), 0.25))

    print("\n=== (4) Landau-Zener: P_dia frente a exp(-pi Delta^2/(2v)) ===")
    print("   %8s %14s %14s %10s" % ("v", "P_num", "P_teoria", "err"))
    for v in (0.05, 0.1, 0.2, 0.5, 1.0, 2.0):
        Pnum = landau_zener(Delta=1.0, v=v)
        Pteo = np.exp(-np.pi * 1.0 / (2 * v))
        print("   %8.3f %14.6e %14.6e %10.2e" % (v, Pnum, Pteo, abs(Pnum - Pteo)))

    print("\n=== (5) codigo de repeticion de 3 cubits ===")
    print("   %8s %14s %14s" % ("p", "p_L = 3p^2-2p^3", "mejora"))
    for p in (0.1, 0.05, 0.01, 0.001):
        pL = 3 * p**2 - 2 * p**3
        print("   %8.4f %14.4e %14s" % (p, pL, "si" if pL < p else "no"))

if __name__ == "__main__":
    main()
