# -*- coding: utf-8 -*-
"""Revision adversarial: voraz (esparso) y cocientes en h=2."""
from math import isqrt
import math

out = open("verify_a3b_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def cols_sparse(A, Jmax):
    cur = {}
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        vv = v * v
        wmax = isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % (A * A + 1)
            d = cur.setdefault(j, {})
            d[z] = d.get(z, 0) + 1
    return cur


say("(4) voraz: aceptar la esfera j si es disjunta de las aceptadas; recorrer j hasta B")
for A in (8, 12, 16, 24, 32, 40, 48):
    B = A * A + 1
    cur = cols_sparse(A, B)
    acc = {}
    tot = 0
    aceptadas = []
    for j in sorted(cur):
        d = cur[j]
        if any(z in acc for z in d):
            continue
        for z, c in d.items():
            acc[z] = c
            tot += c
        aceptadas.append(j)
        if tot >= B:
            break
    say("   A=%2d B=%5d  suma r2 aceptada=%5d  cubre=%s  (%d esferas)"
        % (A, B, tot, tot >= B, len(aceptadas)))

say("")
say("(5) h=2: cocientes")
h2 = {2: 2, 4: 10, 6: 40, 8: 98, 10: 248, 12: 466, 14: 878, 16: 1472}
for A, J in sorted(h2.items()):
    B = A * A + 1
    m2 = (B * B + 3) // 4
    say("   A=%2d J=%5d m2=%6d J/m2=%.4f J/(2B)=%.3f J/(2B*rt)=%.3f J/(2M)=%.3f"
        % (A, J, m2, J / m2, J / (2 * B),
           J / (2 * B * math.sqrt(math.log(2 * B))),
           J / (2 * ((A - 1) ** 2 + 1) // 2)))
q = [J / (((A * A + 1) ** 2 + 3) // 4) for A, J in sorted(h2.items()) if A >= 8]
say("   8<=A<=16: J/m2 en [%.4f, %.4f]" % (min(q), max(q)))
q6 = [J / (((A * A + 1) ** 2 + 3) // 4) for A, J in sorted(h2.items()) if A >= 6]
say("   6<=A<=16: en [%.4f, %.4f]" % (min(q6), max(q6)))
out.close()
