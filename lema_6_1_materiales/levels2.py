"""Escala en h (A pequeno) con numpy, y separacion de niveles de pesos.

(a) J_lin(A,h) para h = 1..5 (A=2) y h = 1..4 (A=4).
(b) Compresion por orbitas: a_j es invariante bajo z -> A z; dimension = #orbitas.
(c) Tres umbrales: J_Q (pesos racionales), J_Z (pesos enteros), J_01 (cubrimiento
    disjunto).  Prueba de integralidad por retículo (HN F de columnas).
"""
from math import isqrt, factorial, pi
import numpy as np
from numpy import int64

P = 2147483647          # 2^31 - 1 (los productos caben en int64)
out = open("levels2_out.txt", "w", encoding="utf-8")


def say(s):
    print(s)
    out.write(s + "\n")
    out.flush()


def shell1(A, Jmax):
    B = A * A + 1
    M = np.zeros((Jmax + 1, B), dtype=int64)
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        for w in range(-R, R + 1):
            j = v * v + w * w
            if j <= Jmax:
                M[j, (v + A * w) % B] += 1
    return M, B


def shell_h(A, h, Jmax):
    """M[j, z] para h coordenadas, z = z1 * B^{h-1} + ... + zh."""
    M, B = shell1(A, Jmax)
    cur = M
    for _ in range(h - 1):
        ncls = cur.shape[1] * B
        nxt = np.zeros((Jmax + 1, ncls), dtype=int64)
        for j1 in range(Jmax + 1):
            r1 = cur[j1]
            if not r1.any():
                continue
            for j2 in range(Jmax + 1 - j1):
                r2 = M[j2]
                if not r2.any():
                    continue
                nxt[j1 + j2] = (nxt[j1 + j2] + np.kron(r1, r2)) % P
        cur = nxt
    return cur, cur.shape[1], B


def orbit_reps(A, B, h):
    """representantes de las orbitas de z -> A z en (Z/B)^h."""
    if h == 1:
        elems = [(z,) for z in range(B)]
    else:
        idx = np.arange(B ** h, dtype=int64)
        # z -> (A z) mod B coordenada a coordenada
        reps = []
        seen = np.zeros(B ** h, dtype=bool)
        coord = np.zeros((B ** h, h), dtype=int64)
        t = idx.copy()
        for k in range(h - 1, -1, -1):
            coord[:, k] = t % B
            t //= B
        while True:
            free = np.nonzero(~seen)[0]
            if len(free) == 0:
                break
            z0 = free[0]
            reps.append(int(z0))
            cur = coord[z0].copy()
            for _ in range(4):
                code = 0
                for k in range(h):
                    code = code * B + int(cur[k])
                seen[code] = True
                cur = (A * cur) % B
        return np.array(reps, dtype=int64)
    # h == 1
    seen = [False] * B
    reps = []
    for z in range(B):
        if not seen[z]:
            reps.append(z)
            cur = z
            for _ in range(4):
                seen[cur] = True
                cur = (A * cur) % B
    return np.array(reps, dtype=int64)


def min_J_span(A, h, Jmax):
    """min J con 1 en span{a_j : j<=J} mod P, con filas comprimidas por orbitas."""
    M, ncls, B = shell_h(A, h, Jmax)
    reps = orbit_reps(A, B, h)
    R = M[:, reps] % P                      # filas = j, columnas = orbitas
    n = R.shape[1]
    basis = []
    inv = lambda x: pow(int(x), P - 2, P)
    ones = np.ones(n, dtype=int64)

    def reduce_vec(v):
        v = v.copy()
        for (p, bv) in basis:
            c = int(v[p])
            if c:
                v = (v - c * bv) % P
        return v

    minJ = None
    rk = 0
    sat = None
    for J in range(Jmax + 1):
        v = R[J]
        if v.any():
            rv = reduce_vec(v)
            p = int(np.nonzero(rv)[0][0]) if rv.any() else None
            if p is not None:
                f = inv(rv[p])
                rv = (rv * f) % P
                basis.append((p, rv))
                basis.sort(key=lambda t: t[0])
                rk += 1
        if rk == len(reps) and sat is None:
            sat = J
        if minJ is None and not reduce_vec(ones).any():
            minJ = J
    return minJ, rk, len(reps), sat


def main():
    say("== (a) J_lin(A,h) y cota inferior general  B (h!)^{1/h} / pi ==")
    say("%3s %2s %8s %7s %8s %11s %11s %10s" %
        ("A", "h", "B^h", "J_lin", "J/(hB)", "cota_inf", "J/cota", "orbitas"))
    for A in [2, 4]:
        for h in [1, 2, 3, 4, 5]:
            B = A * A + 1
            if B ** h > 120000:
                continue
            Jm = min(int(2.5 * h * B) + 8, 3 * B + h + 8)
            if A == 4 and h >= 4:
                Jm = 70
            J, rk, norb, sat = min_J_span(A, h, Jm)
            fh = factorial(h) ** (1.0 / h)
            lb = B * fh / pi
            say("%3d %2d %8d %7s %8s %11.2f %11s %10d" %
                (A, h, B ** h, str(J), ("%.3f" % (J / (h * B))) if J else "-",
                 lb, ("%.2f" % (J / lb)) if J else "-", norb))
    out.close()


if __name__ == "__main__":
    main()
