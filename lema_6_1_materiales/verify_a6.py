# -*- coding: utf-8 -*-
"""Test de solucion ENTERA en un J dado (HNF), para los A de la tabla."""
import sys
import verify_a5 as V

datos = [(26, 373), (28, 521), (30, 596), (32, 745), (36, 905), (40, 1201)]
out = open("verify_a6_out.txt", "w", encoding="utf-8")


def sol_entera(A, J, Jmax):
    cols, m = V.cols_rep(A, max(J, Jmax))
    rows = [cols[j] for j in sorted(cols) if j <= J]
    H = V.hnf_filas(rows)
    v = V.reduce_mod(H, [1] * m, m)
    return not any(v)


for A, JQ in datos:
    B = A * A + 1
    ok = sol_entera(A, JQ, JQ)
    line = "A=%2d B=%5d J_Q=%5d  solucion ENTERA en J_Q: %s" % (A, B, JQ, ok)
    print(line, flush=True)
    out.write(line + "\n")
    out.flush()
out.close()
