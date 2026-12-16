"""Estructura de los niveles de norma: rango, saturacion y dimension h.

(a) h=1: perfil de rango de {a_j : j <= J} sobre las clases z, y comparacion entre
    el primer J con (1 en el span) y el primer J con rango saturado = #orbitas.
    Invariante: a_j(A z) = a_j(z) con A^2 = -1 mod B  (orbitas del grupo de unidades).
(b) h=1,2,3: J_lin(A,h) y contraste con la cota inferior general B (h!)^{1/h} / pi.
(c) Dimension de las funciones invariantes: #orbitas de <A> en (Z/B)^h.

Salida: levels_out.txt
"""
from math import isqrt, factorial, pi
import sys

P = 2305843009213693951     # 2^61 - 1
out = open("levels_out.txt", "w", encoding="utf-8")


def say(s):
    print(s)
    out.write(s + "\n")
    out.flush()


def shell1(A, Jmax):
    """a[j][z] para h=1, j <= Jmax."""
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
    """a^{(h)}[j][z] con z = z1*B^{h-1} + ... + zh ; por convolucion de h=1."""
    t1, B = shell1(A, Jmax, )
    cur = t1
    Bk = B
    for _ in range(h - 1):
        nxt = [[0] * (Bk * B) for _ in range(Jmax + 1)]
        Nj = len(t1) - 1
        for j1 in range(Nj + 1):
            r1 = cur[j1]
            if not any(r1):
                continue
            for j2 in range(Nj + 1 - j1):
                r2 = t1[j2]
                if not any(r2):
                    continue
                row = nxt[j1 + j2]
                for z1 in range(Bk):
                    c1 = r1[z1]
                    if not c1:
                        continue
                    base = z1 * B
                    for z2 in range(B):
                        if r2[z2]:
                            row[base + z2] += c1 * r2[z2]
        cur = nxt
        Bk *= B
    return cur, Bk


def min_j_system(A, h, Jmax, want_profile=False):
    """Minimo J con 1 en el span de a_0..a_J (mod P).  Perfil de rango."""
    tab, ncls = shell_h(A, h, Jmax)
    ncls = len(tab[0])
    inv = lambda x: pow(x, P - 2, P)
    basis = []                       # (pivote, vector normalizado)
    ones = [1] * ncls

    def reduce_vec(vec):
        v = vec[:]
        for (p, bvec) in basis:
            c = v[p]
            if c:
                for i in range(p, ncls):
                    if bvec[i]:
                        v[i] = (v[i] - c * bvec[i]) % P
        return v

    prof = []
    minJ = None
    for J in range(0, Jmax + 1):
        vec = [tab[J][z] % P for z in range(ncls)]
        if any(vec):
            rv = reduce_vec(vec)
            p = next((i for i, x in enumerate(rv) if x), None)
            if p is not None:
                f = inv(rv[p])
                rv = [(x * f) % P for x in rv]
                basis.append((p, rv))
                basis.sort(key=lambda t: t[0])
        r = reduce_vec(ones)
        hit = not any(r)
        if hit and minJ is None:
            minJ = J
        if want_profile:
            prof.append((J, len(basis), hit))
    return minJ, len(basis), ncls, prof


def orbits(B, h):
    """numero de orbitas de <A> (A^2=-1) en (Z/B)^h."""
    A = None
    # A se recupera de B = A^2+1
    A = isqrt(B - 1)
    assert A * A + 1 == B
    def act(z):
        # multiplicar por A en (Z/B)^h  -> z = (z1,...,zh)
        return tuple((A * c) % B for c in z)
    if h == 1:
        elems = [(z,) for z in range(B)]
    else:
        from itertools import product
        elems = list(product(range(B), repeat=h))
    seen = set()
    cnt = 0
    for z in elems:
        if z in seen:
            continue
        cnt += 1
        cur = z
        for _ in range(4):
            seen.add(cur)
            cur = act(cur)
    return cnt


def main():
    say("== (a) h=1: rango, saturacion e invariancia  a_j(A z) = a_j(z) ==")
    say("%4s %5s %7s %8s %9s %9s %10s" %
        ("A", "B", "#orbit", "J(hit)", "rango(J)", "orb/hit", "saturado en"))
    for A in [2, 4, 6, 8, 10, 12, 16, 20, 24, 32]:
        B = A * A + 1
        Jm = int(0.95 * B) + 6
        minJ, rk, ncls, prof = min_j_system(A, 1, Jm, want_profile=True)
        orb = orbits(B, 1)
        sat = next((J for (J, r, hit) in prof if r == orb), None)
        # invariancia: comprobar a_j(A z) == a_j(z)
        tab, _ = shell1(A, Jm)
        inv_ok = all(tab[j][(A * z) % B] == tab[j][z]
                     for j in range(min(Jm, 40) + 1) for z in range(B))
        say("%4d %5d %7d %8s %9d %9d %10s  inv=%s" %
            (A, B, orb, str(minJ), rk, orb, str(sat), "OK" if inv_ok else "FALLA"))

    say("")
    say("== (b) J_lin(A,h) para h=1,2,3 y cota inferior general ==")
    say("%4s %2s %6s %7s %8s %10s %11s %10s" %
        ("A", "h", "B^h", "J_lin", "J/(hB)", "cota_inf", "h!^(1/h)/pi", "ratio_inf"))
    for A in [2, 4, 6]:
        for h in [1, 2, 3]:
            B = A * A + 1
            if B ** h > 6000:
                continue
            Jm = int(min(2.2 * h * B, 4 * B)) + 6
            J, rk, ncls, _ = min_j_system(A, h, Jm)
            fh = factorial(h) ** (1.0 / h)
            lb = B * fh / pi
            say("%4d %2d %6d %7s %8s %10.2f %11.4f %10s" %
                (A, h, B ** h, str(J), ("%.3f" % (J / (h * B))) if J else "-",
                 lb, fh / pi, ("%.3f" % (J / lb)) if J else "-"))

    say("")
    say("== (c) dimension de las funciones invariantes = orbitas de <A> ==")
    for (A, h) in [(2, 1), (2, 2), (2, 3), (4, 1), (4, 2), (6, 1), (6, 2)]:
        B = A * A + 1
        say("   A=%d h=%d B^h=%d  #orbitas=%d  (B^h/4 + O(1))" %
            (A, h, B ** h, orbits(B, h)))
    out.close()


if __name__ == "__main__":
    main()
