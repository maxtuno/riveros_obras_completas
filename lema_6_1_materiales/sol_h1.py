# -*- coding: utf-8 -*-
"""Solucion concreta de 1 = sum_{j<=J} c_j a_j (h=1) modulo P, residuos simetricos.

Uso: python sol_h1.py A J
Imprime: dimension m, numero de columnas, rango, |soporte|, y la lista (j, c_j).
"""
import sys
import numpy as np
import gen_h1 as G

P = G.P
A = int(sys.argv[1])
J = int(sys.argv[2])

js, zs, os_, orb_of, reps, B = G.enumerar(A, J)
m = len(reps)
sel = np.nonzero(js <= J)[0]
columnas = sorted(set(int(x) for x in js[sel]))
M = np.zeros((m, len(columnas)), dtype=np.int64)
cidx = {c: i for i, c in enumerate(columnas)}
for jj, oo in zip(js[sel], os_[sel]):
    M[int(oo), cidx[int(jj)]] += 1
M %= P
b = np.ones(m, dtype=np.int64)
# RREF de [M | b]
R = np.concatenate([M, b.reshape(-1, 1)], axis=1)
ncol = len(columnas)
row = 0
piv = []
for c in range(ncol):
    pr = None
    for r in range(row, m):
        if R[r, c] % P:
            pr = r
            break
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
rk = row
incons = any(not R[r, :ncol].any() and R[r, ncol] % P for r in range(m))
print("A=%d B=%d m=%d  J=%d  columnas=%d  rango=%d  consistente=%s"
      % (A, B, m, J, ncol, rk, not incons))
if incons:
    sys.exit()
sol = np.zeros(ncol, dtype=np.int64)
libres = [c for c in range(ncol) if c not in {c for (_, c) in piv}]
# particular: variables libres = 0
for (r, c) in piv:
    sol[c] = R[r, ncol]
sop = [(columnas[i], int(sol[i]) if int(sol[i]) < P // 2 else int(sol[i]) - P)
       for i in range(ncol) if sol[i] % P]
print("|soporte| = %d  ; max |c| = %d" % (len(sop), max(abs(c) for _, c in sop)))
print("soporte (j, c_j):")
print("  " + ", ".join("%d:%d" % (j, c) for j, c in sop))
den = 1
for _, c in sop:
    den = np.lcm(den, abs(int(c)))
print("mcm de los coeficientes = %d" % den)
