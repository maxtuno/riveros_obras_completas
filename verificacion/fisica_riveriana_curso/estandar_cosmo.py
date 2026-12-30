#!/usr/bin/env python3
"""
Cosmologia estandar (ap. H, grupo F).

(1) Era radiativa: la ecuacion de Friedmann con rho = rho_0 a^{-4} tiene
        a(t) = (t/t_0)^{1/2},   H = 1/(2t).
    Se integra la ecuacion y se ajusta el exponente.

(2) Ecuacion de continuidad: rho propto a^{-n}  <=>  w = n/3 - 1.
    Red de paredes estirada con el universo (densidad comovil constante):
    n = 2  ->  w = -1/3.   Red en scaling (una pared por horizonte):
    n = 1  ->  w = -2/3.  Se verifica con la derivada numerica.

(3) Relacion tiempo-temperatura en la era radiativa:
        t = 0.301 M_P/( sqrt(g_*) T^2 ),   M_P = 1.221e19 GeV.
    Para T = 1 MeV y g_* = 10.75 se obtiene t ~ 0.74 s.

(4) Slow roll con V = (1/2) m^2 phi^2:
        eps = 2 M_P^2/phi^2,  eta = 2 M_P^2/phi^2,  N_e = phi^2/(4 M_P^2).
    Fin de la inflacion en phi = sqrt(2) M_P (eps = 1); con phi_0 = 15 M_P
    se obtiene N_e = 56.25.

(5) Dominacion de paredes: con w = -2/3, a propto t^2 y rho propto t^{-2}.

Uso: python estandar_cosmo.py
"""
import numpy as np

def main():
    # ---------------------------------------------------------------- (1)
    print("=== (1) era radiativa: a propto t^{1/2} ===")
    # unidades: 8 pi G/3 = 1, rho_0 = 1
    C = 1.0
    a0, t0, t1 = 1.0, 0.5, 4.0      # a^2 = 2 t  =>  a(0.5) = 1
    def da_dt(t, a):
        return np.sqrt(C) / a          # H a con rho = rho_0 a^{-4}
    N = 200000
    dt = (t1 - t0) / N
    a = a0
    t = t0
    tramos = []
    for k in range(N):
        k1 = da_dt(t, a)
        k2 = da_dt(t + dt / 2, a + dt * k1 / 2)
        k3 = da_dt(t + dt / 2, a + dt * k2 / 2)
        k4 = da_dt(t + dt, a + dt * k3)
        a += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        t += dt
        if k % (N // 8) == 0:
            tramos.append((t, a))
    # ajuste log a = p log t + c
    xs = np.array([np.log(x[0]) for x in tramos])
    ys = np.array([np.log(x[1]) for x in tramos])
    A = np.vstack([xs, np.ones(len(xs))]).T
    (p, c), *_ = np.linalg.lstsq(A, ys, rcond=None)
    print("   ajuste  a = K t^p  ->  p = %.8f   (teoria 0.5)" % p)
    print("   en t = %.4f:  a_num = %.8f   exacto (2t)^{1/2} = %.8f"
          % (t, a, np.sqrt(2 * t)))
    print("   H = a'/a = 1/(2t): en t = %.4f  H_num = %.6f  1/(2t) = %.6f"
          % (t, da_dt(t, a) / a, 1.0 / (2 * t)))

    # ---------------------------------------------------------------- (2)
    print("\n=== (2) continuidad: rho ~ a^{-n}  <=>  w = n/3 - 1 ===")
    print("   %6s %12s %12s %12s" % ("n", "dln rho/dln a", "w_num", "w_teo"))
    for n in (3, 4, 2, 1, 0):
        a = 2.0
        eps = 1e-5
        rho = lambda a: a ** (-n)
        dl = (np.log(rho(a + eps)) - np.log(rho(a - eps))) / (np.log(a + eps) - np.log(a - eps))
        w = -dl / 3.0 - 1.0
        print("   %6d %12.6f %12.6f %12.4f" % (n, dl, w, n / 3 - 1))
    print("   pared estirada (n=2): w = -1/3 ; red en scaling (n=1): w = -2/3")

    # ---------------------------------------------------------------- (3)
    print("\n=== (3) tiempo-temperatura en la era radiativa ===")
    MP = 1.2209e19     # GeV
    hbar = 6.582119569e-25   # GeV s
    print("   %10s %10s %14s %14s" % ("T (MeV)", "g_*", "t (s) num", "0.301 M_P/sqrt(g T^2)"))
    for (TMeV, gstar) in ((1.0, 10.75), (100.0, 10.75), (1.0, 3.36), (1e4, 106.75)):
        T = TMeV * 1e-3       # GeV
        H = 1.66 * np.sqrt(gstar) * T**2 / MP
        t = hbar / (2 * H)
        t_formula = hbar * 0.301 * MP / (np.sqrt(gstar) * T**2)
        print("   %10.1f %10.2f %14.4e %14.4e" % (TMeV, gstar, t, t_formula))

    # ---------------------------------------------------------------- (4)
    print("\n=== (4) slow roll, V = (1/2) m^2 phi^2 ===")
    phi = 15.0
    eps = 2.0 / phi**2
    N_e = phi**2 / 4.0
    print("   phi = %.1f M_P  ->  eps = %.6f,  eta = %.6f,  N_e = %.4f"
          % (phi, eps, 2.0 / phi**2, N_e))
    print("   fin de la inflacion (eps = 1) en phi = sqrt(2) M_P = %.4f M_P"
          % np.sqrt(2.0))
    # verificacion: d(1/a)/dt para el campo lento
    print("   N_e = phi^2/(4 M_P^2) da %.2f e-folds: suficiente (>50)" % N_e)

    # ---------------------------------------------------------------- (5)
    print("\n=== (5) dominacion de paredes: w = -2/3 ===")
    for w in (1.0 / 3.0, 0.0, -1.0 / 3.0, -2.0 / 3.0, -0.9):
        p = 2.0 / (3.0 * (1.0 + w))
        print("   w = %+8.4f  ->  a ~ t^{%.4f}  (%s)"
              % (w, p, "acelerado" if p > 1 else "frenado"))
    print("   w = -1 (constante cosmologica): a ~ exp(H t), no es ley de potencias")

if __name__ == "__main__":
    main()
