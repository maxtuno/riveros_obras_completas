"""Hechos formalizables del Lema 6.1 (Zhang): estructuras que admiten prueba.

Se verifica y mide:
  L1  L_B = (i-A) Z[i] = {(a,b) in Z^2 : a + A b = 0 mod B},  N(i-A) = B  (ideal)
  L2  phi: Z[i] -> Z/B, phi(v+iw) = v + A w mod B, es anillo (i -> A)
  L3  a_j(z) = #{g en Z[i] : phi(g) = z, N(g) = j}; CRS <-> cubrimiento disjunto
  L4  G(J) = #{g : N(g) <= J}  y  sum_{j in S} r_2(j) = B
  L5  M(A) = max_z min{ N(g) : phi(g) = z }  (radio de cobertura discreto)  vs B/2
  L6  algoritmo voraz: recorre j = 0,1,2,... y acepta la esfera j si es disjunta
  L7  cota inferior provable:  G(J) >= B  (pues sum_{j in S} r_2(j) = B)

Salida: formal_facts_out.txt
"""
from math import isqrt
import sys

out = open("formal_facts_out.txt", "w", encoding="utf-8")


def say(s):
    print(s)
    out.write(s + "\n")
    out.flush()


def phi(A, g, B):
    return (g[0] + A * g[1]) % B


def in_ideal(A, a, b, B):
    return (a + A * b) % B == 0


def check_L1_L2(Amax=24):
    say("== L1/L2: L_B = (i-A)Z[i], criterio y homomorfismo ==")
    ok = True
    for A in range(2, Amax + 1):
        B = A * A + 1
        # (a) todo (i-A)*(p+iq) cumple el criterio
        for p in range(-6, 7):
            for q in range(-6, 7):
                a = -q - A * p
                b = p - A * q
                if not in_ideal(A, a, b, B):
                    ok = False
                    say("   FALLA ideal A=%d (p,q)=(%d,%d)" % (A, p, q))
        # (b) rec': el criterio se lee en la forma a+Ab
        # (c) phi es homomorfismo de anillos
        for p in range(-4, 5):
            for q in range(-4, 5):
                g = (p, q)
                for r in range(-4, 5):
                    for s in range(-4, 5):
                        h = (r, s)
                        gh = (g[0] * h[0] - g[1] * h[1], g[0] * h[1] + g[1] * h[0])
                        if phi(A, gh, B) != phi(A, g, B) * phi(A, h, B) % B:
                            ok = False
    say("   criterio a+Ab=0 mod B, homomorfismo phi(v+iw)=v+Aw: %s" % ("OK" if ok else "FALLA"))
    # (d) N(i-A) = B  y  el numero de clases = B
    say("   N(i-A) = A^2+1 = B : identidad algebraica")
    return ok


def r2(j):
    """numero de representaciones gaussianas de j (ordenadas con signo)."""
    if j < 0:
        return 0
    c = 0
    r = isqrt(j)
    for v in range(-r, r + 1):
        w2 = j - v * v
        w = isqrt(w2)
        if w * w == w2:
            c += 1 if w == 0 else 2
    return c


def shell_map(A, j, B):
    """dict z -> a_j(z) para la esfera j."""
    d = {}
    r = isqrt(j)
    for v in range(-r, r + 1):
        w2 = j - v * v
        w = isqrt(w2)
        if w * w != w2:
            continue
        for ww in ({w, -w} if w else {0}):
            z = (v + A * ww) % B
            d[z] = d.get(z, 0) + 1
    return d


def greedy_cover(A, Jmax):
    """Recorre j creciente; acepta la esfera j si no colisiona.  Devuelve (S, J, completo)."""
    B = A * A + 1
    covered = [0] * B
    S = []
    for j in range(0, Jmax + 1):
        sm = shell_map(A, j, B)
        if sm and all(covered[z] + c <= 1 for z, c in sm.items()):
            S.append(j)
            for z, c in sm.items():
                covered[z] += c
        if all(c == 1 for c in covered):
            return S, j, True
    return S, Jmax, all(c == 1 for c in covered)


def discrete_cover_radius(A):
    """M(A) = max_z min{ N(g) : phi(g)=z }."""
    B = A * A + 1
    best = [None] * B
    J = -1
    while any(b is None for b in best):
        J += 1
        if J > 4 * B:
            break
        sm = shell_map(A, J, B)
        for z in sm:
            if best[z] is None:
                best[z] = J
    # la clase 0 la cubre g = 0 con norma 0
    return max(b if b is not None else -1 for b in best)


def main():
    check_L1_L2()

    say("")
    say("== L5/L7: radio de cobertura discreto M(A), cota B/2, y G(J) ==")
    say("%4s %6s %6s %8s %9s %9s %10s %8s" %
        ("A", "B", "B/2", "M(A)", "M(A)/B", "J_voraz", "G(J_voraz)", "=B?"))
    for A in [2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64]:
        B = A * A + 1
        M = discrete_cover_radius(A)
        S, J, done = greedy_cover(A, int(1.2 * B) + 10)
        G = sum(r2(j) for j in range(0, J + 1))
        say("%4d %6d %6d %8d %9.3f %9s %10d %8s" %
            (A, B, B // 2, M, M / B, str(J) if done else "no", G,
             "si" if G == B else "no"))
    say("")
    say("== L6: algoritmo voraz (acepta esfera j si es disjunta), sum r_2(j) = B ==")
    say("%4s %6s %8s %8s %10s %12s" %
        ("A", "B", "J_voraz", "sum r2", "= B?", "J_voraz/B"))
    for A in [2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 64, 96, 128]:
        B = A * A + 1
        S, J, done = greedy_cover(A, int(2.0 * B) + 20)
        tot = sum(r2(j) for j in S)
        say("%4d %6d %8s %8d %10s %12s" %
            (A, B, str(J) if done else "no", tot, "si" if tot == B else "no",
             ("%.4f" % (J / B)) if done else "-"))
    say("")
    say("  M(A) <= B/2 (Lema de cobertura) y M(A)/B -> 0.5:")
    for A in [8, 16, 32, 64]:
        B = A * A + 1
        say("   A=%3d  B=%5d  M(A)=%5d  B/2=%.1f  (B-M)/sqrt(B)=%.2f" %
            (A, B, discrete_cover_radius(A), B / 2,
             (B - discrete_cover_radius(A)) / B ** 0.5))
    out.close()


if __name__ == "__main__":
    main()
