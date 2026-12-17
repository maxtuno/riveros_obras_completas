# -*- coding: utf-8 -*-
"""J_Z(A,2) rapido: si el sistema es de rango completo (rang = ncol), la solucion
racional es UNICA; se reconstruye y se prueba su integralidad.

Si en algun J el rango < ncol (hay nucleo), se marca para HNF (lento).

Uso: python jz_h2_fast.py
Salida: jz_h2_fast_out.txt
"""
import math
from fractions import Fraction
import numpy as np
from ronda5_h2 import sparse_cols, orbit_map

P = 1000000007
out = open("jz_h2_fast_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def cols_clase(A, h, Jmax):
    reps, ord_, m, N = orbit_map(A, h)
    sc = sparse_cols(A, h, Jmax)
    rep_de = {}
    for code in range(N):
        o = int(ord_[code])
        if o not in rep_de or code < rep_de[o]:
            rep_de[o] = code
    cols = {j: [d.get(rep_de[o], 0) for o in range(m)] for j, d in sc.items()}
    return cols, m


def rac(x, p=P, Bnd=10 ** 6):
    r0, r1, t0, t1 = p, int(x) % p, 0, 1
    while r1 > Bnd:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
    if abs(t1) > Bnd:
        return None
    return (-r1, -t1) if t1 < 0 else (r1, t1)


def analiza(A, h, Jmax):
    cols, m = cols_clase(A, h, Jmax)
    js = [j for j in sorted(cols)]
    say("(A=%d,h=%d) m=%d  j con columna: %s" % (A, h, m, js[:8]))
    for J in js:
        sub = [j for j in js if j <= J and any(cols[j])]
        ncol = len(sub)
        if ncol == 0:
            continue
        M = np.array([[cols[j][z] for j in sub] for z in range(m)], dtype=np.int64)
        # rango mod P y solucion (si unica)
        R = np.concatenate([M % P, np.ones((m, 1), dtype=np.int64)], axis=1)
        row, piv = 0, []
        for c in range(ncol):
            pr = next((r for r in range(row, m) if R[r, c] % P), None)
            if pr is None:
                continue
            if pr != row:
                R[[row, pr]] = R[[pr, row]]
            R[row] = (R[row] * pow(int(R[row, c]), P - 2, P)) % P
            for r in range(m):
                if r != row and R[r, c]:
                    R[r] = (R[r] - int(R[r, c]) * R[row]) % P
            piv.append((row, c))
            row += 1
            if row == m:
                break
        rk = row
        consist = not any(all(R[r, c] == 0 for c in range(ncol)) and R[r, ncol] % P
                          for r in range(m))
        if not consist:
            say("   J=%3d ncol=%3d rango=%3d  1 NO esta en el span (mod P)" % (J, ncol, rk))
            continue
        if rk != ncol:
            say("   J=%3d ncol=%3d rango=%3d  1 en span, NUCLEO dim %d -> hace falta HNF"
                % (J, ncol, rk, ncol - rk))
            continue
        sol = [0] * ncol
        for (r, c) in piv:
            sol[c] = int(R[r, ncol])
        fr = [rac(v) for v in sol]
        if any(x is None for x in fr):
            say("   J=%3d ncol=%3d rango=%3d  reconstruccion fallida" % (J, ncol, rk))
            continue
        entera = all(x[1] == 1 for x in fr)
        if entera:
            say("   J=%3d ncol=%3d rango=%3d  UNICA y ENTERA" % (J, ncol, rk))
        else:
            dens = sorted(set(x[1] for x in fr if x[1] != 1))
            say("   J=%3d ncol=%3d rango=%3d  unica, NO entera (denominadores %s)"
                % (J, ncol, rk, dens[:4]))


analiza(2, 2, 6)
analiza(4, 2, 14)
analiza(6, 2, 48)
analiza(8, 2, 108)
out.close()
