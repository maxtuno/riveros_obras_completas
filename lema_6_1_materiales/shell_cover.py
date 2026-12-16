"""Transferencia Riveros -> Zhang: identidad de pesos comunes (Lema 6.1) como
cubrimiento disjunto / codificacion unica.

Contexto (Zhang, Lema 6.1):
    B = A^2 + 1,  h >= 1,  z in (Z/B)^h
    a_j(z) = #{(v,w) in Z^{2h} : v + A w = z mod B, ||v||^2 + ||w||^2 = j}
    existen c_0..c_{H_h} con  sum_j c_j a_j(z) = 1  para todo z,  H_h = floor(h N0^2/12), N0 = 4B.

Observacion clave: A^2 = -1 mod B, asi que v + A w = v + i w mod B en Z[i]/(B), y
||v||^2 + ||w||^2 = |v + i w|^2 es la NORMA GAUSSIANA.  Por tanto
    a_j(z) = #{ g in Z[i]^h : g = z mod B, N(g) = j }.

Dos versiones de la identidad:
  (D) DISJUNTA / codificacion unica:   sum_{j <= J} a_j(z) = 1  para todo z  (pesos 1,
      cada clase cubierta exactamente una vez; analogo de DSOP / unique encoding).
  (L) LINEAL:  existen c_j racionales con soporte en j <= J y sum c_j a_j(z) = 1.

Este script mide, con aritmetica exacta, el minimo J para cada (A,h) y lo compara
con H_h del paper.  Escribe lineas a shell_cover_out.txt.
"""

from itertools import product
from fractions import Fraction
import sys


def shell_tables(A, h, Jmax):
    """a_j(z): dict (z, j) -> cuenta, enumerando (v,w) en Z^{2h} con norma <= Jmax."""
    B = A * A + 1
    r = int(Jmax ** 0.5) + 1
    tab = {}
    if h == 1:
        rng = range(-r, r + 1)
        for v in rng:
            for w in rng:
                j = v * v + w * w
                if j > Jmax:
                    continue
                z = ((v + A * w) % B,)
                tab[(z, j)] = tab.get((z, j), 0) + 1
    elif h == 2:
        rng = range(-r, r + 1)
        for v1 in rng:
            for w1 in rng:
                j1 = v1 * v1 + w1 * w1
                if j1 > Jmax:
                    continue
                for v2 in rng:
                    for w2 in rng:
                        j = j1 + v2 * v2 + w2 * w2
                        if j > Jmax:
                            continue
                        z = ((v1 + A * w1) % B, (v2 + A * w2) % B)
                        tab[(z, j)] = tab.get((z, j), 0) + 1
    else:
        raise NotImplementedError("h <= 2 en el barrido")
    return tab, B


def all_residues(B, h):
    if h == 1:
        return [(z,) for z in range(B)]
    return list(product(range(B), repeat=h))


def disjoint_cover_scan(A, h, Jmax):
    """Minimo J con sum_{j<=J} a_j(z) = 1 para todo z (cubrimiento disjunto exacto)."""
    tab, B = shell_tables(A, h, Jmax)
    zs = all_residues(B, h)
    cum = {z: 0 for z in zs}
    for J in range(0, Jmax + 1):
        for z in zs:
            cum[z] += tab.get((z, J), 0)
        if all(c == 1 for c in cum.values()):
            return J, tab, B
        if any(c > 1 for c in cum.values()):
            return None, tab, B
    return None, tab, B


def minimal_linear_support(A, h, Jmax):
    """Minimo J tal que 1 esta en span_Q{ a_j : j <= J }  (eliminacion incremental)."""
    tab, B = shell_tables(A, h, Jmax)
    zs = all_residues(B, h)
    n = len(zs)
    idx = {z: i for i, z in enumerate(zs)}
    # base echelonizada: lista de (pivote, vector normalizado)
    basis = []          # list of lists (len n), pivots increasing
    target = in_span = None

    def reduce_vec(vec):
        v = vec[:]
        for (p, bvec) in basis:
            if v[p] != 0:
                f = v[p]
                v = [x - f * y for x, y in zip(v, bvec)]
        return v

    ones = [Fraction(1)] * n
    for J in range(0, Jmax + 1):
        vec = [Fraction(tab.get((z, J), 0)) for z in zs]
        if any(x != 0 for x in vec):
            rv = reduce_vec(vec)
            p = next((i for i, x in enumerate(rv) if x != 0), None)
            if p is not None:
                f = rv[p]
                rv = [x / f for x in rv]
                basis.append((p, rv))
                basis.sort(key=lambda t: t[0])
        # test: esta ones en el span?
        r = reduce_vec(ones)
        if all(x == 0 for x in r):
            return J, len(basis), tab, B
    return None, len(basis), tab, B


def H_h(A, h):
    B = A * A + 1
    N0 = 4 * B
    return h * N0 * N0 // 12


def main():
    out = open("shell_cover_out.txt", "w", encoding="utf-8")
    def say(s):
        print(s); out.write(s + "\n"); out.flush()

    say("== Cubrimiento disjunto y soporte minimo: (A,h) vs H_h del paper ==")
    say("%4s %3s %5s %8s %9s %9s %9s %9s" %
        ("A", "h", "B", "H_h", "J_disj", "J_lin", "span_dim", "H_h/J_lin"))
    casos = [(2, 1, 60), (2, 2, 80),
             (4, 1, 120), (4, 2, 80),
             (6, 1, 200), (8, 1, 300), (10, 1, 400), (12, 1, 500)]
    for (A, h, Jm) in casos:
        B = A * A + 1
        Jd, tab, B = disjoint_cover_scan(A, h, Jm)
        Jl, dim, tab2, B = minimal_linear_support(A, h, Jm)
        Hh = H_h(A, h)
        say("%4d %3d %5d %8d %9s %9s %9d %9s" %
            (A, h, B, Hh, str(Jd), str(Jl), dim,
             ("%.1f" % (Hh / Jl)) if Jl else "-"))
    out.close()


if __name__ == "__main__":
    main()
