# -*- coding: utf-8 -*-
"""J_Q(A,2) con la convencion CORRECTA (conteo por clase, un representante por orbita).

Compara con los valores que dio ronda5_h2 (que sumaba por orbita).
"""
import numpy as np
from ronda5_h2 import sparse_cols, orbit_map

P = 1000000007


def cols_por_clase(A, h, Jmax):
    reps, orb, m, N = orbit_map(A, h)
    sc = sparse_cols(A, h, Jmax)
    # representante de cada orbita: el menor code de la orbita
    rep_de = {}
    for code in range(N):
        o = int(orb[code])
        if o not in rep_de or code < rep_de[o]:
            rep_de[o] = code
    cols = {}
    for j, d in sc.items():
        v = np.zeros(m, dtype=np.int64)
        for o, code in rep_de.items():
            if code in d:
                v[o] = d[code]
        cols[j] = v
    return cols, m, N


def JQ(cols, m, p=P):
    e = np.ones(m, dtype=np.int64)
    basis = []
    for j in sorted(cols):
        v = cols[j] % p
        for (piv, b) in basis:
            f = int(v[piv])
            if f:
                v = (v - f * b) % p
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = int(nz[0])
            v = (v * pow(int(v[piv]), p - 2, p)) % p
            basis.append((piv, v))
            basis.sort(key=lambda t: t[0])
        e2 = e.copy()
        for (piv, b) in basis:
            f = int(e2[piv])
            if f:
                e2 = (e2 - f * b) % p
        if not e2.any():
            return j, len(basis)
        e = e2
    return None, len(basis)


print("%3s %6s %8s %9s %9s %s" % ("A", "B", "m2", "J_Q(clase)", "J_Q(orbita)", "cambia"))
prev = {2: 2, 4: 10, 6: 40, 8: 98, 10: 248, 12: 466, 14: 878, 16: 1472}
for A in (2, 4, 6, 8, 10, 12, 14, 16):
    B = A * A + 1
    Jmax = int(6 * B) + 20
    cols, m, N = cols_por_clase(A, 2, Jmax)
    J, rk = JQ(cols, m)
    print("%3d %6d %8d %9s %9s %s"
          % (A, B, m, str(J), str(prev[A]), "SI" if J != prev[A] else "no"))
