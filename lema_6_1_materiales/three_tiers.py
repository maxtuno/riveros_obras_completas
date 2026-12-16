"""Umbrales por tipo de peso: J_Q (racional), J_Z (entero), J_01 (disjunto 0/1).

Usa compresion por orbitas (a_j(A z)=a_j(z)) y pruebas exactas con Fraction + HNF
para la integralidad.  Salida: three_tiers_out.txt
"""
from fractions import Fraction
from math import gcd, lcm, isqrt

P = 2305843009213693951
out = open("three_tiers_out.txt", "w", encoding="utf-8")


def say(s):
    print(s)
    out.write(s + "\n")
    out.flush()


def egcd(a, b):
    old_r, r, old_s, s = a, b, 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
    if old_r < 0:
        old_r, old_s = -old_r, -old_s
    return old_r, old_s


def shell1(A, Jmax):
    B = A * A + 1
    tab = [[0] * B for _ in range(Jmax + 1)]
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        for w in range(-R, R + 1):
            j = v * v + w * w
            if j <= Jmax:
                tab[j][(v + A * w) % B] += 1
    return tab, B


def shell_h(A, h, Jmax):
    base, B = shell1(A, Jmax)
    cur = base
    for _ in range(h - 1):
        nBk = len(cur[0]) * B
        nxt = [[0] * nBk for _ in range(Jmax + 1)]
        for j1 in range(Jmax + 1):
            r1 = cur[j1]
            if not any(r1):
                continue
            for j2 in range(Jmax + 1 - j1):
                r2 = base[j2]
                if not any(r2):
                    continue
                row = nxt[j1 + j2]
                for z1, c1 in enumerate(r1):
                    if c1:
                        off = z1 * B
                        for z2, c2 in enumerate(r2):
                            if c2:
                                row[off + z2] += c1 * c2
        cur = nxt
    return cur, len(cur[0]), B


def orbit_reps(A, B, h):
    n = B ** h
    seen = [False] * n
    reps = []
    for code in range(n):
        if seen[code]:
            continue
        reps.append(code)
        t = code
        digs = []
        for _ in range(h):
            digs.append(t % B)
            t //= B
        cur = digs[:]
        for _ in range(4):
            c2 = 0
            for d in reversed(cur):
                c2 = c2 * B + d
            seen[c2] = True
            cur = [(A * d) % B for d in cur]
    return reps


def jQ(A, h, Jmax):
    tab, ncls, B = shell_h(A, h, Jmax)
    reps = orbit_reps(A, B, h)
    R = [[tab[j][z] % P for z in reps] for j in range(Jmax + 1)]
    n = len(reps)
    inv = lambda x: pow(x, P - 2, P)
    basis = []

    def red(v):
        v = v[:]
        for (p, b) in basis:
            c = v[p]
            if c:
                for i in range(p, n):
                    if b[i]:
                        v[i] = (v[i] - c * b[i]) % P
        return v
    ones = [1] * n
    for J in range(Jmax + 1):
        v = R[J]
        if any(v):
            rv = red(v)
            p = next((i for i, x in enumerate(rv) if x), None)
            if p is not None:
                f = inv(rv[p])
                rv = [(x * f) % P for x in rv]
                basis.append((p, rv))
                basis.sort(key=lambda t: t[0])
        if not any(red(ones)):
            return J, tab, reps, B
    return None, tab, reps, B


def rref(rows, ncol):
    m = len(rows)
    M = [[Fraction(x) for x in row[:ncol]] + [Fraction(1)] for row in rows]
    piv = []
    r = 0
    for c in range(ncol):
        p = next((rr for rr in range(r, m) if M[rr][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for rr in range(m):
            if rr != r and M[rr][c] != 0:
                f = M[rr][c]
                M[rr] = [a - f * b for a, b in zip(M[rr], M[r])]
        piv.append(c)
        r += 1
    for rr in range(r, m):
        if all(x == 0 for x in M[rr][:ncol]) and M[rr][ncol] != 0:
            return None, None, None
    x0 = [Fraction(0)] * ncol
    for i, c in enumerate(piv):
        x0[c] = M[i][ncol]
    free = [c for c in range(ncol) if c not in piv]
    ker = []
    for f in free:
        v = [Fraction(0)] * ncol
        v[f] = Fraction(1)
        for i, c in enumerate(piv):
            v[c] = -M[i][f]
        L = 1
        for x in v:
            L = lcm(L, x.denominator)
        ker.append([int(x * L) for x in v])
    return x0, ker, piv


def hnf(cols, n):
    basis = []
    for v in cols:
        v = list(v)
        for i in range(len(basis)):
            p, b = basis[i]
            if v[p] != 0:
                g, s = egcd(b[p], v[p])
                t = (g - s * b[p]) // v[p]
                nb = [s * b[k] + t * v[k] for k in range(n)]
                vv = [(b[p] // g) * v[k] - (v[p] // g) * b[k] for k in range(n)]
                basis[i] = (p, nb)
                v = vv
        nz = next((k for k in range(n) if v[k] != 0), None)
        if nz is not None:
            basis.append((nz, v))
            basis.sort(key=lambda t: t[0])
    return basis


def in_lat(vec, basis, n):
    v = list(vec)
    for (p, b) in basis:
        if v[p] % b[p] != 0:
            return False
        q = v[p] // b[p]
        if q:
            v = [v[k] - q * b[k] for k in range(n)]
    return all(x == 0 for x in v)


def integral_ok(rows, ncol):
    """Existe x entero con rows . x = 1 ?  (subespacio racional x0 + W)."""
    x0, ker, piv = rref(rows, ncol)
    if x0 is None:
        return None
    d = len(ker)
    if d == 0:
        # solucion unica: integral sii todos los denominadores son 1
        return all(x.denominator == 1 for x in x0)
    # ecuaciones de W = span_Q(ker): nucleo de la matriz con filas ker
    A = [[Fraction(ker[k][i]) for i in range(ncol)] for k in range(d)]
    pivc = []
    r = 0
    for c in range(ncol):
        p = next((rr for rr in range(r, d) if A[rr][c] != 0), None)
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for rr in range(d):
            if rr != r and A[rr][c] != 0:
                f = A[rr][c]
                A[rr] = [a - f * b for a, b in zip(A[rr], A[r])]
        pivc.append(c)
        r += 1
    free = [c for c in range(ncol) if c not in pivc]
    eqs = []
    for f in free:
        m = [Fraction(0)] * ncol
        m[f] = Fraction(1)
        for i, c in enumerate(pivc):
            m[c] = -A[i][f]
        eqs.append(m)
    L1 = 1
    for row in eqs:
        for x in row:
            L1 = lcm(L1, x.denominator)
    Mint = [[int(x * L1) for x in row] for row in eqs]
    b = [sum(Fraction(Mint[i][j]) * x0[j] for j in range(ncol))
         for i in range(len(Mint))]
    L2 = 1
    for x in b:
        L2 = lcm(L2, x.denominator)
    Mint = [[L2 * v for v in row] for row in Mint]
    b = [int(x * L2) for x in b]
    k = len(Mint)
    cols = [[Mint[i][j] for i in range(k)] for j in range(ncol)]
    basis = hnf(cols, k)
    return in_lat(b, basis, k)


def main():
    say("== J_Q y J_Z (pesos racionales vs enteros), filas comprimidas por orbitas ==")
    say("%3s %2s %6s %7s %7s %7s %8s %9s" %
        ("A", "h", "B", "J_Q", "J_Z", "J01", "extra", "sol. basica"))
    for (A, h) in [(2, 1), (4, 1), (6, 1), (8, 1), (10, 1), (12, 1),
                   (2, 2), (4, 2), (6, 2)]:
        B = A * A + 1
        Jm = int(1.7 * h * B) + 12
        JQ, tab, reps, B = jQ(A, h, Jm)
        rows = [[tab[j][z] for j in range(Jm + 1)] for z in reps]
        JZ = None
        extra = "-"
        if JQ is not None:
            # solucion basica en J_Q: integral?
            x0, ker, piv = rref([r[:JQ + 1] for r in rows], JQ + 1)
            ints = all(x.denominator == 1 for x in x0)
            is01 = all(x in (0, 1) for x in x0)
            extra = ("basica entera" if ints else
                     ("0/1" if is01 else "den=%d" % max(x.denominator for x in x0)))
            if ints:
                JZ = JQ
            else:
                for J in range(JQ, min(JQ + 25, Jm + 1)):
                    ok = integral_ok([r[:J + 1] for r in rows], J + 1)
                    if ok:
                        JZ = J
                        break
        say("%3d %2d %6d %7s %7s %7s %8s %9s" %
            (A, h, B, str(JQ), str(JZ), "-", extra,
             "0/1" if JQ is not None and False else ""))
    out.close()


if __name__ == "__main__":
    main()
