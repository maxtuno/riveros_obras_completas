# -*- coding: utf-8 -*-
"""Tablas consolidadas de la cuarta ronda (revision: generacion h=1 y h >= 2).

Escribe ronda4_tablas.txt con:
  T1  h=1: A, B, m, M(A), formula ceil(B/2-sqrt(B)+1/2), J_Q, J*, J_Q/J*, D
  T2  h>=2: J_Q con certificado exacto (de niveles2_tabla.txt)
  T3  h=1: rango(J^*), deficit d=m-rango(J^*), rango(J_Q), D_M (valores distintos de M)
  T4  M(A) frente a la formula en todos los A pares <= 300 (resumen)
"""
import math
import numpy as np
from n2_sieve import n2_indicator
import gen_h1 as G

# J_Q(A,1) certificados (niveles2.py) y denominador del certificado
JQ1 = {2: (1, 1), 4: (5, 1), 6: (13, 1), 8: (29, 1), 10: (41, 1), 12: (73, 1),
       14: (97, 1), 16: (136, 1), 20: (218, 1), 24: (338, 1), 26: (373, 1),
       28: (521, 1), 30: (596, 1), 32: (745, 4), 36: (905, 1), 40: (1201, 3)}

out = open("ronda4_tablas.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


NN = 40000
ok = n2_indicator(NN)
pref = [0] * (NN + 1)
c = 0
for n in range(NN + 1):
    c += ok[n]
    pref[n] = c


def Jstar(m):
    lo, hi = 0, NN
    while lo < hi:
        mid = (lo + hi) // 2
        if pref[mid] >= m:
            hi = mid
        else:
            lo = mid + 1
    return lo


say("T1.  h=1: M(A), la formula ceil(B/2 - sqrt(B) + 1/2), J_Q certificado, J*, J_Q/J*")
say("%3s %6s %6s %6s %8s %6s %7s %6s %8s %4s" %
    ("A", "B", "m", "M(A)", "formula", "J_Q", "J*", "JQ/J*", "m-rk(J*)", "D"))
for A in sorted(JQ1):
    B = A * A + 1
    m = (B + 3) // 4
    Mv, mx, Bx, _ = G.mins_orbita(A, B // 2 + 20)
    MA = int(Mv.max())
    Js = Jstar(m)
    hist, _, _, _, _ = G.rango_por_J(A, Js)
    rk = hist[-1][1]
    jq, D = JQ1[A]
    say("%3d %6d %6d %6d %8.3f %6d %7d %6.3f %8d %4d" %
        (A, B, m, MA, B / 2 - math.sqrt(B) + 0.5, jq, Js, jq / Js, m - rk, D))

say("")
say("T2.  h>=2: J_Q con certificado exacto (niveles2_tabla.txt)")
for l in open("niveles2_tabla.txt", encoding="utf-8"):
    if l.strip():
        say("   " + l.rstrip())

say("")
say("T3.  deficit de rango en J* y en J_Q; D_M = numero de valores distintos de M(O)")
say("%3s %6s %8s %8s %9s %7s" % ("A", "m", "rk(J*)", "def(J*)", "D_M", "D_M/m"))
for A in [8, 10, 12, 16, 20, 24, 32, 40, 48, 64]:
    B = A * A + 1
    m = (B + 3) // 4
    Mv, mx, Bx, _ = G.mins_orbita(A, B // 2 + 20)
    Js = Jstar(m)
    hist, _, _, _, _ = G.rango_por_J(A, Js)
    rk = hist[-1][1]
    say("%3d %6d %8d %8d %9d %7.3f" % (A, m, rk, m - rk, len(np.unique(Mv)),
                                      len(np.unique(Mv)) / m))

say("")
say("T4.  M(A) = ceil(B/2 - sqrt(B) + 1/2) en todos los A pares 2..300")
iguales, total = 0, 0
for A in range(2, 301, 2):
    B = A * A + 1
    Mv, mx, Bx, _ = G.mins_orbita(A, B // 2 + 10)
    if int(Mv.max()) == math.ceil(B / 2 - math.sqrt(B) + 0.5):
        iguales += 1
    total += 1
say("   coincidencias: %d de %d" % (iguales, total))
out.close()
