# -*- coding: utf-8 -*-
"""Busqueda exhaustiva de cubrimientos {0,1} con soporte h, A=2 (B=5), h<=7.

a_j^{(h)}(z) = # {g in Z[i]^h : phi_h(g)=z, N(g)=j}.
Busca S subconjunto de {0,...,Jmax} con sum_{j in S} a_j(z) = 1 para toda z.
"""
from itertools import combinations

B = 5


def columnas(h, Jmax):
    cur = {0: {0: 1}}          # h=1: a_0 = delta_0
    a1 = {}
    for v in range(-4, 5):
        for w in range(-4, 5):
            j = v * v + w * w
            if j > Jmax:
                continue
            z = (v + 2 * w) % B
            d = a1.setdefault(j, {})
            d[z] = d.get(z, 0) + 1
    cur = a1
    for _ in range(2, h + 1):
        nxt = {}
        for j1, d1 in cur.items():
            for j2, d2 in a1.items():
                j = j1 + j2
                if j > Jmax:
                    continue
                tgt = nxt.setdefault(j, {})
                for z1, c1 in d1.items():
                    base = z1 * B
                    for z2, c2 in d2.items():
                        tgt[base + z2] = tgt.get(base + z2, 0) + c1 * c2
        cur = nxt
    return cur


for h in (1, 2, 3, 4, 5, 6, 7):
    Jmax = h + 1
    N = B ** h
    cols = columnas(h, Jmax)
    # descartar j sin columna
    dispo = sorted(cols)
    hallado = None
    for k in range(1, len(dispo) + 1):
        for S in combinations(dispo, k):
            acc = {}
            for j in S:
                for z, c in cols[j].items():
                    acc[z] = acc.get(z, 0) + c
            if len(acc) == N and all(c == 1 for c in acc.values()):
                hallado = S
                break
        if hallado:
            break
    print("h=%d B^h=%d Jmax=%d -> cubrimiento {0,1} de soporte <=%d: %s"
          % (h, N, Jmax, Jmax, hallado))
