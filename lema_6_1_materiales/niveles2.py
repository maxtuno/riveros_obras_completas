# -*- coding: utf-8 -*-
"""J_Q(A,h) exacto por la definicion literal (conteo por clase), h >= 1.

Columnas por convolucion de normas (a_j^{(h)} = producto de h copias de a^{(1)}):
  a_j^{(h)}(z_1,...,z_h) = sum_{j_1+...+j_h = j} prod_i a_{j_i}^{(1)}(z_i).
Se trabaja por CLASE (no por orbita). Como a_j y 1 son U-invariantes, se restringe
a un representante por orbita (isomorfismo en el subespacio U-invariante).

Rigor:
  * 1 not in span mod P  =>  1 not in span over Q      =>  J_Q(Q) >= J_0
  * certificado exacto en J_0 (solucion racional recomprobada sobre Z) => J_Q = J_0

Uso: python niveles2.py tabla | python niveles2.py A h [Jmax]
"""
import sys
import math
from fractions import Fraction
import numpy as np

P = 1000000007


# ---------------------------------------------------------------- orbitas
def orbitas_h(A, h):
    B = A * A + 1
    N = B ** h
    codes = np.arange(N, dtype=np.int64)
    digs = np.empty((N, h), dtype=np.int64)
    r = codes.copy()
    for i in range(h - 1, -1, -1):
        digs[:, i] = r % B
        r //= B
    imgs = []
    for mul, neg in ((1, False), (A, False), (1, True), (A, True)):
        d = digs * mul % B
        if neg:
            d = (-d) % B
        code = np.zeros(N, dtype=np.int64)
        for i in range(h):
            code = code * B + d[:, i]
        imgs.append(code)
    canon = np.minimum.reduce(imgs)
    reps, orb_id = np.unique(canon, return_inverse=True)
    return reps, len(reps), N


# ------------------------------------------------------- columnas (convolucion)
def columnas(A, h, Jmax):
    B = A * A + 1
    cur = {}
    R = math.isqrt(Jmax)
    for v in range(-R, R + 1):
        vv = v * v
        wmax = math.isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            d = cur.get(j)
            if d is None:
                d = np.zeros(B, dtype=np.int64)
                cur[j] = d
            d[z] += 1
    a1 = cur
    for k in range(2, h + 1):
        nxt = {}
        for j in range(Jmax + 1):
            acc = None
            for j1 in range(j + 1):
                if j1 in a1 and (j - j1) in cur:
                    t = np.outer(cur[j - j1], a1[j1]).ravel()
                    acc = t if acc is None else acc + t
            if acc is not None:
                nxt[j] = acc
        cur = nxt
    return cur


def a_orb(A, h, Jmax):
    reps, m, N = orbitas_h(A, h)
    cols = columnas(A, h, Jmax)
    return {j: v[reps] for j, v in cols.items()}, m, N


# ------------------------------------------------------------- busqueda mod P
def buscador(cols, m):
    ones = np.ones(m, dtype=np.int64)
    basis = []
    J0 = None
    pivotes = []
    for j in sorted(cols):
        v = cols[j] % P
        for (p, b) in basis:
            f = int(v[p])
            if f:
                v -= f * b
                v %= P
        nz = np.nonzero(v)[0]
        if len(nz):
            p = int(nz[0])
            v = (v * pow(int(v[p]), P - 2, P)) % P
            basis.append((p, v))
            basis.sort(key=lambda t: t[0])
            pivotes.append(p)
        e = ones.copy()
        for (p2, b2) in basis:
            f = int(e[p2])
            if f:
                e -= f * b2
                e %= P
        if not e.any():
            J0 = j
            break
    return J0, basis, pivotes


# --------------------------------------------------------------- certificados
def rac_rec(x, P, Bnd=10 ** 6):
    r0, r1, t0, t1 = P, int(x) % P, 0, 1
    while r1 > Bnd:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
    if abs(t1) > Bnd:
        return None
    num, den = r1, t1
    return (-num, -den) if den < 0 else (num, den)


def bareiss_solve(Aq, bq):
    """resuelve Aq x = bq exacto (enteros) por Bareiss; devuelve lista de Fraction."""
    n = len(Aq)
    M = [list(map(int, Aq[i])) + [int(bq[i])] for i in range(n)]
    prev = 1
    for k in range(n - 1):
        piv = None
        for i in range(k, n):
            if M[i][k]:
                piv = i
                break
        if piv is None:
            return None
        M[k], M[piv] = M[piv], M[k]
        for i in range(k + 1, n):
            f = M[i][k]
            if f:
                for j in range(k + 1, n + 1):
                    num = M[k][k] * M[i][j] - f * M[k][j]
                    if num % prev:
                        # division no exacta: caer a aritmetica racional
                        F = [[Fraction(M[a][b]) for b in range(n + 1)] for a in range(n)]
                        for kk in range(n):
                            p = None
                            for ii in range(kk, n):
                                if F[ii][kk]:
                                    p = ii
                                    break
                            if p is None:
                                return None
                            F[kk], F[p] = F[p], F[kk]
                            for ii in range(kk + 1, n):
                                fac = F[ii][kk] / F[kk][kk]
                                if fac:
                                    for jj in range(kk, n + 1):
                                        F[ii][jj] -= fac * F[kk][jj]
                        x = [Fraction(0)] * n
                        for i2 in range(n - 1, -1, -1):
                            s2 = F[i2][n]
                            for j2 in range(i2 + 1, n):
                                s2 -= F[i2][j2] * x[j2]
                            x[i2] = s2 / F[i2][i2]
                        return x
                    M[i][j] = num // prev
            M[i][k] = 0
        prev = M[k][k]
    x = [Fraction(0)] * n
    for i in range(n - 1, -1, -1):
        s = Fraction(M[i][n])
        for j in range(i + 1, n):
            s -= M[i][j] * x[j]
        x[i] = s / M[i][i]
    return x


def certifica(cols, m, J):
    """intenta certificar 1 in span{a_j : j<=J} exactamente sobre Q."""
    js = [j for j in sorted(cols) if j <= J]
    M = np.stack([cols[j] for j in js], axis=1)
    # 1) RREF mod P + reconstruccion racional
    ncol = len(js)
    R = np.concatenate([M % P, np.ones((m, 1), dtype=np.int64)], axis=1)
    row, piv = 0, []
    orig = np.arange(m)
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
            orig[[row, pr]] = orig[[pr, row]]
        R[row] = (R[row] * pow(int(R[row, c]), P - 2, P)) % P
        for r in range(m):
            if r != row and R[r, c]:
                R[r] = (R[r] - int(R[r, c]) * R[row]) % P
        piv.append((row, c))
        row += 1
        if row == m:
            break
    sol = np.zeros(ncol, dtype=np.int64)
    for (r, c) in piv:
        sol[c] = R[r, ncol]
    fr = [rac_rec(int(sol[i]), P) for i in range(ncol)]
    if all(x is not None for x in fr):
        D = 1
        for (a_, b_) in fr:
            D = D * b_ // math.gcd(D, b_)
        cD = [fr[i][0] * (D // fr[i][1]) for i in range(ncol)]
        lhs = [sum(int(M[r, i]) * int(cD[i]) for i in range(ncol)) for r in range(m)]
        if all(v == D for v in lhs):
            return ("racional", D, [(js[i], fr[i]) for i in range(ncol) if fr[i][0]])
    # 2) menor no singular (filas originales x columnas pivote), sistema cuadrado exacto
    cols_p = [js[c] for (_, c) in piv]
    rows_p = [int(orig[r]) for (r, _) in piv]
    rk = len(piv)
    Aq = [[int(cols[j][r]) for j in cols_p] for r in rows_p]
    bq = [1] * rk
    x = bareiss_solve(Aq, bq)
    if x is None:
        return None
    D = 1
    for v in x:
        D = D * v.denominator // math.gcd(D, v.denominator)
    cD = [int(v * D) for v in x]
    acc = np.zeros(m, dtype=object)
    for j, c in zip(cols_p, cD):
        if c:
            acc = acc + cols[j].astype(object) * c
    if all(int(v) == D for v in acc):
        return ("cuadrado", D, [(j, (c, D)) for j, c in zip(cols_p, cD) if c])
    return None


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "tabla":
        with open("niveles2_tabla.txt", "w", encoding="utf-8") as fi:
            def say(s):
                print(s, flush=True)
                fi.write(s + "\n")
                fi.flush()
            say("J_Q(A,h) por la definicion literal (conteo por clase), con certificado exacto")
            say("%3s %2s %10s %7s %7s %8s %7s %s" %
                ("A", "h", "B^h", "m", "J_Q", "h*M(A)", "D", "via"))
            casos = [(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8),
                     (4, 1), (4, 2), (4, 3), (4, 4),
                     (6, 1), (6, 2), (8, 1), (8, 2),
                     (10, 1), (10, 2), (12, 1), (14, 1), (16, 1), (20, 1),
                     (24, 1), (32, 1), (40, 1)]
            for (A, h) in casos:
                B = A * A + 1
                N = B ** h
                if N > 90000:
                    say("%3d %2d   B^h=%d omitido" % (A, h, N))
                    continue
                m = (N + 3) // 4
                M1 = math.ceil(B / 2 - math.sqrt(B) + 0.5)
                Jmax = min(N - 1, max(6, 3 * h * M1 + 2 * A + 12,
                                      int(1.3 * B) if h == 1 else 0))
                cols, mx, Nx = a_orb(A, h, Jmax)
                J0, basis, piv = buscador(cols, mx)
                if J0 is None:
                    say("%3d %2d %10d %7d   J_Q > %d  (subir Jmax)" % (A, h, N, mx, Jmax))
                    continue
                cert = certifica(cols, mx, J0)
                if cert is None:
                    say("%3d %2d %10d %7d %7d %8d   certificado NO" % (A, h, N, mx, J0, h * M1))
                else:
                    via, D, sop = cert
                    say("%3d %2d %10d %7d %7d %8d %7d %s(|sop|=%d)"
                        % (A, h, N, mx, J0, h * M1, D, via, len(sop)))
    else:
        A = int(sys.argv[1])
        h = int(sys.argv[2])
        Jmax = int(sys.argv[3]) if len(sys.argv) > 3 else 2 * (A * A + 1) + 20
        cols, m, N = a_orb(A, h, Jmax)
        J0, basis, piv = buscador(cols, m)
        print("A=%d h=%d B^h=%d m=%d Jmax=%d J_Q=%s" % (A, h, N, m, Jmax, J0))
        if J0 is not None:
            cert = certifica(cols, m, J0)
            if cert is None:
                print("certificado: NO")
            else:
                via, D, sop = cert
                print("certificado: %s  D=%d  |soporte|=%d" % (via, D, len(sop)))
                print("solucion:", ", ".join("%d:%d/%d" % (j, a_, b_) for j, (a_, b_) in sop))


if __name__ == "__main__":
    main()
