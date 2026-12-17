# -*- coding: utf-8 -*-
"""Estructura en bloques del rango (h=1): formula refinada.

Se ordenan las orbitas O por M(O) (norma minima) y se agrupan:
  mu_1 < mu_2 < ... < mu_L     valores distintos de M
  k_r = #{O : M(O) = mu_r}
  c_r(J) = #{j in [mu_r, mu_{r+1}) : j <= J, j = u^2+v^2}
La matriz (orbitas x shells) es triangular por bloques, luego
  rango(J) <= sum_r min(k_r, c_r(J))   <= min(m, N2(J))
Formula refinada (C_blk):  rango(J) = sum_r min(k_r, c_r(J)) para todo J.
"""
import sys
import numpy as np
import gen_h1 as G


def bloques(A, Jmax):
    M, m, B, _ = G.mins_orbita(A, Jmax)
    vals, cnt = np.unique(M, return_counts=True)
    N2p = G.N2_prefijo(Jmax)
    return M, m, B, vals, cnt, N2p


def pred(vals, cnt, N2p, J):
    tot = 0
    for r in range(len(vals)):
        mu = int(vals[r])
        if mu > J:
            break
        nxt = int(vals[r + 1]) if r + 1 < len(vals) else J + 1
        hi = min(nxt - 1, J)
        lo = N2p[mu - 1] if mu >= 1 else 0
        c = N2p[hi] - lo if hi >= mu else 0
        tot += min(int(cnt[r]), c)
    return tot


def main():
    print("%4s %6s %8s %8s %8s %8s %8s %8s" %
          ("A", "m", "J*", "rango", "pred_blk", "def_real", "def_blk", "N2"))
    for A in [6, 8, 10, 12, 14, 16, 20, 24, 28, 32, 36, 40, 48, 56, 64]:
        B = A * A + 1
        m = (B + 3) // 4
        Jmax = int(1.25 * B) + 80
        M, m, Bx, vals, cnt, N2p = bloques(A, Jmax)
        Jstar = next(j for j in range(Jmax + 1) if N2p[j] >= m)
        hist, _, _, _, _ = G.rango_por_J(A, Jstar)
        rk = hist[-1][1]
        p = pred(vals, cnt, N2p, Jstar)
        print("%4d %6d %8d %8d %8d %8d %8d %8d" %
              (A, m, Jstar, rk, p, m - rk, m - p, N2p[Jstar]))


if __name__ == "__main__":
    main()
