#!/usr/bin/env python3
"""
Termodinamica y materia condensada (ap. H, grupo C).

(1) Capacidad calorifica de Landau:  Delta C = T_c alpha^2 / (2 beta).
    Se comprueba derivando numericamente f(T) arriba y abajo de T_c.

(2) Exponents criticos de campo medio del Ising (Curie-Weiss)
        m = tanh((m + h)/T)      (unidades zJ = 1, k_B = 1)
    beta = 1/2, gamma = 1, delta = 3, por ajuste de datos numericos.

(3) Punto critico de van der Waals: Z_c = p_c v_c/(R T_c) = 3/8 y ecuacion
    reducida p_r = 8 T_r/(3 v_r - 1) - 3/v_r^2.

(4) Superconductor de niobio (datos declarados en el codigo):
    Delta C = 4 B_c(0)^2/(mu0 T_c)  (ley parabolica) frente a  2 gamma T_c.

(5) Numero de Ginzburg  Gi = (k_B T_c/(xi^3 Delta C))^2  para Nb y para un
    superconductor de alta Tc.

Uso: python estandar_termo.py
"""
import numpy as np
from math import log

# ------------------------------------------------------------------ (1)
def landau_f(T, a=1.0, b=1.0, Tc=1.0):
    """f libre minimizada en chi (rama estable)."""
    t = T - Tc
    # rama ordenada si a*t<0
    if t < 0:
        chi2 = -a * t / b
        return -0.25 * a**2 * t**2 / b
    return 0.0

def main():
    a, b, Tc = 1.0, 1.0, 1.0
    h = 1e-4
    # C = -T d2f/dT2 ; se evalua en T justo por debajo y por encima
    Tb, Ta = Tc - 1e-3, Tc + 1e-3
    # derivada segunda por diferencias en cada lado (rama)
    def C_lado(T0, lado):
        if lado < 0:
            # rama ordenada: f = -a^2 (T-Tc)^2/(4b)
            return -T0 * (-a**2 / (2 * b)) * (-1)
        return 0.0
    # mejor: derivada numerica de f con la formula explicita
    def d2f(T):
        h = 1e-6
        return (landau_f(T + h) - 2 * landau_f(T) + landau_f(T - h)) / h**2
    print("=== (1) capacidad calorifica de Landau ===")
    print("   Delta C teorico = T_c alpha^2/(2 beta) = %.6f" % (Tc * a**2 / (2 * b)))
    print("   C(T_c^-) = -T_c f'' = %.6f   C(T_c^+) = %.6f"
          % (-Tc * d2f(Tc - 1e-4), -Tc * d2f(Tc + 1e-4)))
    print("   salto numerico = %.6f" % (-Tc * d2f(Tc - 1e-4) + Tc * d2f(Tc + 1e-4)))

    # ---------------------------------------------------------------- (2)
    print("\n=== (2) Ising de campo medio: m = tanh((m+h)/T) ===")
    def m_campo(T, h=0.0):
        """Raiz fisica (mayor) de m = tanh((m+h)/T). Biseccion con el signo de h."""
        if h >= 0.0:
            lo, hi = 0.0, 1.0
        else:
            lo, hi = -1.0, 0.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            f = mid - np.tanh((mid + h) / T)
            if f > 0:
                hi = mid
            else:
                lo = mid
        return 0.5 * (lo + hi)

    ts = [1e-2, 3e-3, 1e-3, 3e-4, 1e-4, 3e-5]
    xs, ys = [], []
    for t in ts:
        T = 1.0 - t
        m = m_campo(T)
        xs.append(log(t))
        ys.append(log(m))
    A = np.vstack([xs, np.ones(len(xs))]).T
    (beta_fit, c0), *_ = np.linalg.lstsq(A, np.array(ys), rcond=None)
    print("   ajuste log m = beta log(1-T) + c   ->  beta = %.6f (teoria 0.5)" % beta_fit)

    # susceptibilidad (derivada de m respecto de h en h = 0, rama rota)
    h = 1e-8
    for T in (0.99, 0.95, 0.9):
        chi_n = (m_campo(T, h) - m_campo(T, 0.0)) / h
        chi_t = 1.0 / (2.0 * (1.0 - T))
        print("   T=%.3f  chi_num = %.4f   chi_teoria 1/(2(1-T)) = %.4f" % (T, chi_n, chi_t))
    for T in (1.01, 1.05, 1.1):
        chi_n = (m_campo(T, h) - m_campo(T, 0.0)) / h
        chi_t = 1.0 / (T - 1.0)
        print("   T=%.3f  chi_num = %.4f   chi_teoria 1/(T-1) = %.4f" % (T, chi_n, chi_t))

    # gamma por ajuste, lado T > T_c
    xs, ys = [], []
    for t in (1e-2, 3e-3, 1e-3, 3e-4):
        T = 1.0 + t
        chi = (m_campo(T, h) - m_campo(T, 0.0)) / h
        xs.append(log(t))
        ys.append(log(chi))
    A = np.vstack([xs, np.ones(len(xs))]).T
    (gamma_fit, _), *_ = np.linalg.lstsq(A, np.array(ys), rcond=None)
    print("   ajuste log chi = -gamma log(T-1) + c  ->  gamma = %.6f (teoria 1)"
          % (-gamma_fit))

    # delta: m(h) en T = Tc
    print("   en T = T_c:  m ~ h^{1/delta}")
    hs = [1e-4, 1e-5, 1e-6, 1e-7]
    xx = [log(hh) for hh in hs]
    yy = [log(m_campo(1.0, hh)) for hh in hs]
    A = np.vstack([xx, np.ones(len(xx))]).T
    (delta_fit, _), *_ = np.linalg.lstsq(A, np.array(yy), rcond=None)
    print("      ajuste m ~ h^{1/delta}  ->  1/delta = %.6f (teoria 1/3)" % delta_fit)

    # ---------------------------------------------------------------- (3)
    print("\n=== (3) van der Waals ===")
    # p = R T/(v-b) - a/v^2 ; punto critico: v_c = 3b, p_c = a/(27 b^2), T_c = 8a/(27 R b)
    b_ = 1.0
    vc, Tc_, pc = 3 * b_, 8.0 / 27.0, 1.0 / 27.0     # con a = R = b = 1
    Zc = pc * vc / Tc_
    print("   v_c = 3b,  T_c = 8a/(27Rb),  p_c = a/(27b^2)")
    print("   Z_c = p_c v_c/(R T_c) = %.6f  (3/8 = %.6f)" % (Zc, 0.375))
    # comprobacion: dp/dv = 0 y d2p/dv2 = 0 en el punto critico
    def p(v, T):
        return T / (v - 1.0) - 1.0 / v**2
    hh = 1e-4
    print("   dp/dv|c = %.3e   d2p/dv2|c = %.3e"
          % ((p(vc + hh, Tc_) - p(vc - hh, Tc_)) / (2 * hh),
             (p(vc + hh, Tc_) - 2 * p(vc, Tc_) + p(vc - hh, Tc_)) / hh**2))
    print("   ecuacion reducida: p_r = 8 T_r/(3 v_r - 1) - 3/v_r^2")
    for vr in (1.5, 2.0, 3.0):
        pr = 8 * 1.0 / (3 * vr - 1) - 3.0 / vr**2
        print("      v_r=%.1f  T_r=1  ->  p_r = %.6f" % (vr, pr))

    # ---------------------------------------------------------------- (4)
    print("\n=== (4) niobio: Delta C  vs  2 gamma T_c ===")
    mu0 = 4e-7 * np.pi
    Tc_nb = 9.2          # K
    Bc0 = 0.198          # T  (campo critico termodinamico a T=0)
    gamma_mol = 7.8e-3   # J mol^-1 K^-2
    rho = 8.57e3         # kg m^-3
    Mmol = 92.906e-3     # kg mol^-1
    n_mol = rho / Mmol   # mol m^-3
    gamma_v = gamma_mol * n_mol
    print("   gamma volumetrico = %.1f J m^-3 K^-2" % gamma_v)
    dC_bc = 4 * Bc0**2 / (mu0 * Tc_nb)
    dC_2g = 2 * gamma_v * Tc_nb
    print("   Delta C (ley parabolica, 4 B_c^2/(mu0 T_c)) = %.1f J m^-3 K^-1" % dC_bc)
    print("   Delta C (BCS, 2 gamma T_c)                  = %.1f J m^-3 K^-1" % dC_2g)
    print("   cociente = %.4f  (discrepancia %.1f %%)"
          % (dC_bc / dC_2g, 100 * abs(dC_bc / dC_2g - 1)))

    # ---------------------------------------------------------------- (5)
    print("\n=== (5) numero de Ginzburg  Gi = (k_B T_c/(xi^3 Delta C))^2 ===")
    kB = 1.380649e-23
    for nombre, Tcn, xi, dC in (("Nb", 9.2, 39e-9, dC_bc),
                                ("alta Tc (valores declarados)", 92.0, 1.5e-9, 2.0e5)):
        ratio = kB * Tcn / (xi**3 * dC)
        print("   %-30s xi=%6.2f nm  dC=%9.1f" % (nombre, xi * 1e9, dC))
        print("      ratio=%.3e   Gi=%.3e" % (ratio, ratio**2))
    print("   Gi << 1: campo medio valido.  Gi ~ 1: falla.")

if __name__ == "__main__":
    main()
