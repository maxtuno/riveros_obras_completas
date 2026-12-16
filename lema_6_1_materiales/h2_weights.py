"""Pesos exactos de la identidad del Lema 6.1 en h=2, A=6,8 (soporte minimo).

Reconstruccion racional por CRT + Euclides extendido, y verificacion en Z.
Salida: h2_weights_out.txt
"""
from math import isqrt
from fractions import Fraction
import sys

out = open("h2_weights_out.txt", "w", encoding="utf-8")


def say(s):
    print(s)
    out.write(s + "\n")
    out.flush()


P1 = 2305843009213693951          # 2^61 - 1
P2 = 2305843009213693921          # primo auxiliar (se comprueba abajo)
P3 = 2147483647                   # 2^31 - 1


def is_prime(n):
    if n < 2:
        return False
    for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in [2, 3, 5, 7, 11, 13, 17]:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def shells2(A, Jmax):
    """a_j(z) para h=2: z = z1*B + z2 ; devuelve dict[(z,j)] = cuenta."""
    B = A * A + 1
    tab = {}
    R = isqrt(Jmax)
    pts = []
    for v in range(-R, R + 1):
        for w in range(-R, R + 1):
            j = v * v + w * w
            if j <= Jmax:
                pts.append(((v + A * w) % B, j))
    for (z1, j1) in pts:
        for (z2, j2) in pts:
            j = j1 + j2
            if j <= Jmax:
                key = (z1 * B + z2, j)
                tab[key] = tab.get(key, 0) + 1
    return tab, B


def solve_mod(A, h, Jmax, P):
    tab, B = shells2(A, Jmax)
    zs = B * B
    m = Jmax + 1
    inv = lambda x: pow(x, P - 2, P)
    rows = [[tab.get((z, j), 0) % P for j in range(m)] + [1] for z in range(zs)]
    n = zs
    piv = []
    r = 0
    for c in range(m):
        p = next((rr for rr in range(r, n) if rows[rr][c]), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        f = inv(rows[r][c])
        rows[r] = [(x * f) % P for x in rows[r]]
        for rr in range(n):
            if rr != r and rows[rr][c]:
                g = rows[rr][c]
                rows[rr] = [(x - g * y) % P for x, y in zip(rows[rr], rows[r])]
        piv.append(c)
        r += 1
        if all(not rows[rr][m] for rr in range(r, n)):
            sol = [0] * m
            for i, c2 in enumerate(piv):
                sol[c2] = rows[i][m]
            return sol, tab, B
    return None, tab, B


def ratrec(a, m):
    """reconstruccion racional de a mod m (|num|, den <= sqrt(m/2))."""
    r0, r1 = m, a % m
    t0, t1 = 0, 1
    lim = isqrt(m // 2)
    while r1 > lim:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
    if t1 < 0:
        r1, t1 = -r1, -t1
    if t1 == 0 or t1 > lim:
        return None
    return Fraction(r1, t1)


def main():
    for (A, J) in [(6, 40), (8, 98)]:
        B = A * A + 1
        sol1, tab, B = solve_mod(A, 2, J, P1)
        sol2, _, _ = solve_mod(A, 2, J, P2)
        if sol1 is None or sol2 is None:
            say("A=%d J=%d: sin solucion mod P" % (A, J))
            continue
        M = P1 * P2
        sol = []
        for j in range(J + 1):
            # CRT
            a1, a2 = sol1[j], sol2[j]
            k = (a2 - a1) % P2 * pow(P1 % P2, -1, P2) % P2
            x = (a1 + P1 * k) % M
            sol.append(ratrec(x, M))
        if any(s is None for s in sol):
            say("A=%d J=%d: reconstruccion racional fallida" % (A, J))
            continue
        supp = [(j, s) for j, s in enumerate(sol) if s != 0]
        # verificacion exacta en Q sobre todas las clases
        ok = True
        for z in range(B * B):
            tot = sum(s * tab.get((z, j), 0) for j, s in supp)
            if tot != 1:
                ok = False
                break
        maxbit = max(max(s.numerator.bit_length(), s.denominator.bit_length())
                     for _, s in supp)
        ints = all(s.denominator == 1 for _, s in supp)
        is01 = all(s in (0, 1) for _, s in supp)
        say("A=%d h=2 B=%d J=%d: soporte=%d  maxbit=%d  enteros=%s  0/1=%s  verifica=%s"
            % (A, B, J, len(supp), maxbit, ints, is01, "OK" if ok else "FALLA"))
        if len(supp) <= 25:
            say("      " + ", ".join("c_%d=%s" % (j, s) for j, s in supp))
    out.close()


if __name__ == "__main__":
    main()
