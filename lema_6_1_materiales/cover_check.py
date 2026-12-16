"""La identidad del Lema 6.1 como CUBRIMIENTO DISJUNTO (pesos 0/1, sin denominadores).

Para (A,h), B = A^2+1:
  a_j(z) = #{(v,w) in Z^{2h} : v + A w = z (mod B), ||v||^2 + ||w||^2 = j}

Cubrimiento disjunto: existe S (conjunto de normas al cuadrado) con
        sum_{j in S} a_j(z) = 1      para toda clase z in (Z/B)^h.
Equivale a que { g in Z^{2h} : ||g||^2 in S } es un sistema completo de
representantes de Z^{2h}/L_B^h, es decir una CODIFICACION UNICA de las B^h clases.

Se busca S por eliminacion modular (primo P) y se verifica la identidad en Z.
"""
import sys
from itertools import product

P = 2305843009213693951


def shells(A, h, Jmax):
    B = A * A + 1
    tab = {}
    R = int(Jmax ** 0.5) + 1
    if h == 1:
        for v in range(-R, R + 1):
            for w in range(-R, R + 1):
                j = v * v + w * w
                if j <= Jmax:
                    z = (v + A * w) % B
                    tab[(z, j)] = tab.get((z, j), 0) + 1
        return tab, B
    for v1 in range(-R, R + 1):
        for w1 in range(-R, R + 1):
            j1 = v1 * v1 + w1 * w1
            if j1 > Jmax:
                continue
            for v2 in range(-R, R + 1):
                for w2 in range(-R, R + 1):
                    j = j1 + v2 * v2 + w2 * w2
                    if j > Jmax:
                        continue
                    z = ((v1 + A * w1) % B) * B + (v2 + A * w2) % B
                    tab[(z, j)] = tab.get((z, j), 0) + 1
    return tab, B


def find_cover(A, h, Jmax):
    """Devuelve (J, S, tab, B) con S soporte de la solucion basica, o (None,...)."""
    tab, B = shells(A, h, Jmax)
    zs = list(range(B)) if h == 1 else list(range(B * B))
    n = len(zs)
    inv = lambda x: pow(x, P - 2, P)
    basis = []       # (pivote, vec normalizado, j de origen)
    sol_terms = []   # para reconstruir: eliminacion registrada
    # matriz aumentada: columnas j y RHS=1
    rows = [[tab.get((z, j), 0) % P for j in range(Jmax + 1)] + [1] for z in zs]
    m = Jmax + 1
    pivots = []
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
        pivots.append(c)
        r += 1
        # consistencia?
        ok = True
        for rr in range(r, n):
            if not any(rows[rr][:m]) and rows[rr][m]:
                ok = False
                break
        if ok:
            # comprobar si el sistema completo ya es consistente (todas las filas resto 0)
            if all(not rows[rr][m] for rr in range(r, n)):
                sol = [0] * m
                for i, c2 in enumerate(pivots):
                    sol[c2] = rows[i][m]
                return c, sol, tab, B
    return None, None, tab, B


def verify_cover(A, h, sol, tab, B, J):
    zs = range(B) if h == 1 else range(B * B)
    for z in zs:
        s = sum(sol[j] * tab.get((z, j), 0) for j in range(J + 1))
        if s != 1:
            return False
    return True


def main():
    out = open("cover_out.txt", "w", encoding="utf-8")

    def say(s):
        print(s); out.write(s + "\n"); out.flush()

    say("== Cubrimiento disjunto con pesos 0/1  (Lema 6.1 de Zhang) ==")
    say("%4s %2s %6s %8s %8s %9s %8s %8s %10s" %
        ("A", "h", "B", "J_cover", "H_h", "H_h/J", "|S|", "0/1?", "verifica"))
    casos1 = [(2, 1), (4, 1), (6, 1), (8, 1), (10, 1), (12, 1), (16, 1), (2, 2),
              (4, 2), (6, 2), (8, 2), (16, 2), (32, 1), (64, 1)]
    for (A, h) in casos1:
        B = A * A + 1
        Jm = int(1.6 * B * h) + 8
        J, sol, tab, B = find_cover(A, h, Jm)
        if J is None:
            say("%4d %2d %6d  no encontrado (Jmax=%d)" % (A, h, B, Jm))
            continue
        S = [j for j in range(J + 1) if sol[j] % P]
        is01 = all(sol[j] % P == 1 for j in S)
        ok = is01 and verify_cover(A, h, [x % P for x in sol], tab, B, J)
        Hh = h * (4 * B) ** 2 // 12
        say("%4d %2d %6d %8d %8d %9.1f %8d %8s %10s" %
            (A, h, B, J, Hh, Hh / J, len(S), "SI" if is01 else "no",
             "OK" if ok else "FALLA"))
        if len(S) <= 20:
            say("        S = %s" % S)
    out.close()


if __name__ == "__main__":
    main()
