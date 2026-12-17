# -*- coding: utf-8 -*-
"""Cota rigurosa: J_Z(8,2) >= 102.

Argumento: si el rango mod P de las columnas {a_j : j<=J} es = ncol (numero de
columnas no nulas), entonces el rango sobre Q tambien es ncol (rank_Q <= rank_Fp),
luego hay a lo sumo UNA solucion racional. Se reconstruye y se comprueba EXACTA
sobre Z que no es entera. Luego no hay solucion entera en J.

Comprueba J=98,99,100,101 y tambien J_Z(6,2)=44, J_Z(2,2)=2, J_Z(4,2)=10.
"""
from fractions import Fraction
import numpy as np
from jz_h2_fast import cols_clase

P = 1000000007
out = open("jz82_cota_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def analiza(A, h, Js, Jmax):
    cols, m = cols_clase(A, h, Jmax)
    for J in Js:
        sub = [j for j in sorted(cols) if j <= J and any(cols[j])]
        ncol = len(sub)
        M = np.array([[cols[j][z] for j in sub] for z in range(m)], dtype=np.int64)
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
        if rk != ncol:
            say("(A=%d,h=%d,J=%d): rango %d < ncol %d -> unicidad NO probada"
                % (A, h, J, rk, ncol))
            continue
        sol = [0] * ncol
        for (r, c) in piv:
            sol[c] = int(R[r, ncol])

        def rac(x, Bnd=10 ** 6):
            r0, r1, t0, t1 = P, int(x) % P, 0, 1
            while r1 > Bnd:
                q = r0 // r1
                r0, r1 = r1, r0 - q * r1
                t0, t1 = t1, t0 - q * t1
            if abs(t1) > Bnd:
                return None
            return (-r1, -t1) if t1 < 0 else (r1, t1)
        fr = [rac(v) for v in sol]
        if any(x is None for x in fr):
            say("(A=%d,h=%d,J=%d): reconstruccion fallida" % (A, h, J))
            continue
        # comprobacion EXACTA con Fraction en todas las orbitas
        acc = [Fraction(0)] * m
        for i, j in enumerate(sub):
            f = Fraction(fr[i][0], fr[i][1])
            if f:
                col = cols[j]
                for z in range(m):
                    if col[z]:
                        acc[z] += f * col[z]
        exacto = all(a == 1 for a in acc)
        entera = all(x[1] == 1 for x in fr)
        dens = sorted(set(x[1] for x in fr if x[1] != 1))
        say("(A=%d,h=%d,J=%3d) rango=%d=ncol=%d  solucion unica  exacta=%s  entera=%s  den=%s"
            % (A, h, J, rk, ncol, exacto, entera, dens[:4] if dens else "-"))


analiza(2, 2, [2], 8)
analiza(4, 2, [10], 14)
analiza(6, 2, [40, 41], 46)
analiza(8, 2, [98, 99, 100, 101], 104)
out.close()
