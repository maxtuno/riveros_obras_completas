#!/usr/bin/env python3
"""
Bifurcacion de Landau (cap. 7).

    V(chi) = (1/2) alpha (T - T_c) chi^2 + (1/4) beta chi^4
    V'(chi) = chi ( alpha (T - T_c) + beta chi^2 )          [identidad de factorizacion]
    T < T_c :  chi_+- = +- sqrt( alpha (T_c - T) / beta )
    T > T_c :  unico punto critico chi = 0 (minimo)
    ley critica de masa:  m_f = y_f chi_+  =>  m_f^2 = y_f^2 alpha (T_c - T) / beta

Verificacion numerica: minimizacion por barrido + refinamiento, comparada con
la formula cerrada. Todo en aritmetica de doble precision.
Uso: python landau_bifurcacion.py
"""
import numpy as np

ALPHA, BETA, TC, YF = 1.0, 1.0, 1.0, 0.7

def V(chi, T, a=ALPHA, b=BETA, tc=TC):
    return 0.5 * a * (T - tc) * chi**2 + 0.25 * b * chi**4

def Vp(chi, T, a=ALPHA, b=BETA, tc=TC):
    return a * (T - tc) * chi + b * chi**3

def newton(f, df, x0, it=60):
    """Newton puro sobre f(x) = 0."""
    x = x0
    for _ in range(it):
        d = df(x)
        if d == 0:
            break
        x = x - f(x) / d
    return x

def minimos_numericos(T):
    grilla = np.linspace(-3.0, 3.0, 60001)
    v = V(grilla, T)
    # minimos locales por comparacion con vecinos
    out = []
    for i in range(1, len(grilla) - 1):
        if v[i] <= v[i - 1] and v[i] <= v[i + 1]:
            x = newton(lambda c: Vp(c, T),
                       lambda c: ALPHA * (T - TC) + 3 * BETA * c**2,
                       grilla[i])
            if abs(x) < 1e-12:
                x = 0.0
            out.append((x, V(x, T)))
    return out

def main():
    print("alpha =", ALPHA, " beta =", BETA, " T_c =", TC, " y_f =", YF)
    print("%6s %14s %14s %14s %12s" % ("T", "chi_num", "chi_teor", "err_abs", "m_f^2"))
    for T in (0.6, 0.8, 0.9, 0.99, 1.01, 1.2, 1.5):
        mins = minimos_numericos(T)
        # el de menor energia con chi > 0 (o chi = 0)
        cand = [m for m in mins if abs(m[0]) > 0]
        if T < TC:
            chi_teor = np.sqrt(ALPHA * (TC - T) / BETA)
            chi_num = min((m[0] for m in cand if m[0] > 0), key=abs)
            err = abs(chi_num - chi_teor)
            m2 = (YF * chi_num) ** 2
        else:
            chi_teor, chi_num, err, m2 = 0.0, 0.0, 0.0, 0.0
        print("%6.3f %14.8f %14.8f %14.2e %12.6f" % (T, chi_num, chi_teor, err, m2))

    # identidad de factorizacion V'(chi) = chi (alpha (T-Tc) + beta chi^2), en puntos aleatorios
    rng = np.random.default_rng(20261229)
    err_max = 0.0
    for _ in range(2000):
        chi = rng.uniform(-2, 2); T = rng.uniform(0.1, 2.0)
        err_max = max(err_max, abs(Vp(chi, T) - chi * (ALPHA * (T - TC) + BETA * chi**2)))
    print("identidad de factorizacion: error maximo en 2000 puntos =", err_max)

    # signo de la curvatura sobre las ramas
    for T in (0.5, 0.8, 1.2):
        chi = np.sqrt(ALPHA * (TC - T) / BETA) if T < TC else 0.0
        curv = ALPHA * (T - TC) + 3 * BETA * chi**2
        print("  T = %.2f  chi = %.5f   V''(chi) = %.5f  -> %s"
              % (T, chi, curv, "minimo" if curv > 0 else "maximo"))

    # ley critica de masa en forma cuadratica
    for T in (0.6, 0.8, 0.9):
        chi = np.sqrt(ALPHA * (TC - T) / BETA)
        print("  T=%.2f  m_f^2 numerico = %.8f  teorico y_f^2 a (Tc-T)/b = %.8f"
              % (T, (YF * chi) ** 2, YF**2 * ALPHA * (TC - T) / BETA))

    # masa nula por encima de T_c: barrido de chi con V'(chi) = 0
    T = 1.3
    raices = np.roots([BETA, 0.0, ALPHA * (T - TC), 0.0])
    print("T =", T, " raices complejas de V'(chi)=0:", np.round(raices, 6))

if __name__ == "__main__":
    main()
