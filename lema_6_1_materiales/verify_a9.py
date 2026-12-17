# -*- coding: utf-8 -*-
"""Iteracion 5: N_2(30949), N_2(31693) y las 19 razones J_Q/J*."""
from math import isqrt


def n2_pref(N):
    ok = bytearray(N + 1)
    R = isqrt(N)
    for v in range(R + 1):
        vv = v * v
        for w in range(isqrt(N - vv) + 1):
            ok[vv + w * w] = 1
    pref = [0] * (N + 1)
    c = 0
    for n in range(N + 1):
        c += ok[n]
        pref[n] = c
    return pref


P = n2_pref(40000)
print("N2(30949) =", P[30949], " m(178) =", (178 ** 2 + 4) // 4)
print("N2(31693) =", P[31693], " m(180) =", (180 ** 2 + 4) // 4)
print("N2(31684) =", P[31684], " (=178^2)")

print()
print("19 razones J_Q/J* (de conjetura_75_grande.txt):")
rows = []
for l in open('conjetura_75_grande.txt', encoding='utf-8'):
    p = l.split()
    if p and p[0].isdigit() and len(p) == 9:
        rows.append(p)
vals = [float(r[7]) for r in rows]
print("   n =", len(rows), " min =", min(vals), " max =", max(vals))
print("   en [0.994, 1.047]:", min(vals) >= 0.994 and max(vals) <= 1.047)
