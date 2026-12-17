# -*- coding: utf-8 -*-
"""Deficit d(A)=m-rank(J*) y su proporcion respecto a m."""
import numpy as np
from math import isqrt
import gen_h1 as G

print("%4s %7s %7s %9s %8s" % ("A", "m", "rk(J*)", "d", "d/m"))
datos = []
for A in [8, 10, 12, 14, 16, 20, 24, 28, 32, 36, 40, 48, 56, 64]:
    B = A * A + 1
    m = (B + 3) // 4
    Jmax = int(1.3 * B) + 80
    M, mm, BB, _ = G.mins_orbita(A, Jmax)
    N2p = G.N2_prefijo(Jmax)
    Js = next(j for j in range(Jmax + 1) if N2p[j] >= m)
    hist, _, _, _, _ = G.rango_por_J(A, Js)
    rk = hist[-1][1]
    d = m - rk
    datos.append((A, d, d / m))
    print("%4d %7d %7d %9d %7.2f%%" % (A, m, rk, d, 100 * d / m))
print()
print("d:", [d for _, d, _ in datos])
print("A:", [a for a, _, _ in datos])
print("d/m min %.3f  max %.3f" % (min(x[2] for x in datos), max(x[2] for x in datos)))
