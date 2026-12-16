"""Pesos exactos (Q) de la identidad del Lema 6.1 a soporte minimo y su efecto
en el numero de tuplas de frecuencia N_f de la Prop. 8.1.

(a) Solucion exacta con Fraction para (A,h) pequenos: pesos, soporte, bit-length.
(b) Verificacion directa de sum_j c_j a_j(z) = 1 en todas las clases.
(c) Tabla de N_f (paper: m_i = H_h; nuevo: m_i = J_lin) y constante resultante.
"""
from fractions import Fraction
from itertools import product
import sys

from shell_cover import shell_tables, all_residues, H_h


def exact_basic_solution(A, h, J):
    """Solucion basica exacta (echelon) del sistema sum_{j<=J} c_j a_j(z) = 1."""
    tab, B = shell_tables(A, h, J)
    zs = all_residues(B, h)
    n = len(zs)
    rows = []
    for z in zs:
        rows.append([Fraction(tab.get((z, j), 0)) for j in range(J + 1)] + [Fraction(1)])
    ncol = J + 1
    piv = []
    r = 0
    for c in range(ncol):
        p = next((rr for rr in range(r, n) if rows[rr][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for rr in range(n):
            if rr != r and rows[rr][c] != 0:
                f = rows[rr][c]
                rows[rr] = [a - f * b for a, b in zip(rows[rr], rows[r])]
        piv.append(c)
        r += 1
    for rr in range(r, n):
        if all(v == 0 for v in rows[rr][:ncol]) and rows[rr][ncol] != 0:
            return None, tab, B
    sol = [Fraction(0)] * ncol
    for i, c in enumerate(piv):
        sol[c] = rows[i][ncol]
    return sol, tab, B


def bitlen(q):
    num = abs(q.numerator).bit_length()
    den = q.denominator.bit_length()
    return max(num, den)


def main():
    out = open("exact_weights_out.txt", "w", encoding="utf-8")

    def say(s):
        print(s); out.write(s + "\n"); out.flush()

    casos = [(2, 1, 1), (2, 1, 33), (2, 2, 2), (2, 2, 66),
             (4, 1, 5), (4, 1, 385), (4, 2, 10),
             (6, 1, 13), (8, 1, 29), (10, 1, 41)]
    say("== (a)-(b) solucion exacta y verificacion ==")
    say("%3s %2s %4s %5s %6s %6s %8s %8s %7s" %
        ("A", "h", "B", "J", "soporte", "maxbit", "verifica", "H_h/J", "tablas"))
    for (A, h, J) in casos:
        sol, tab, B = exact_basic_solution(A, h, J)
        if sol is None:
            say("%3d %2d %4d %5d INCONSISTENTE" % (A, h, B, J))
            continue
        supp = [(j, c) for j, c in enumerate(sol) if c != 0]
        maxbit = max(bitlen(c) for _, c in supp) if supp else 0
        # verificacion directa
        zs = all_residues(B, h)
        ok = all(sum(c * tab.get((z, j), 0) for j, c in enumerate(sol)) == 1 for z in zs)
        say("%3d %2d %4d %5d %6d %6d %8s %8.1f %7d" %
            (A, h, B, J, len(supp), maxbit, "OK" if ok else "FALLA",
             H_h(A, h) / J, len(supp)))
        if len(supp) <= 8 and B <= 17:
            say("      pesos: " + ", ".join("c_%d=%s" % (j, c) for j, c in supp))

    say("")
    say("== (c) N_f = prod_i L'_i con L'_i = 8 h_i (m_i+1), 2g+2 tablas ==")
    from math import ceil, log2
    say("%5s %5s %5s %6s %7s %12s %12s %12s %9s %9s" %
        ("n", "a", "d", "g", "log2Y", "N_f paper", "N_f nuevo", "ratio", "c_paper", "c_nuevo"))
    for n in [32, 64, 128, 256, 512, 1024, 4096]:
        a = ceil(n ** 0.5)
        d = ceil((12 * n / ceil(log2(n))) ** 0.5)
        g = -(-a // d)
        Ar = 1 << -(-n // (2 * a))
        B = Ar * Ar + 1
        Y = B ** g
        hh = a                     # grupo maximo por nivel (cota holgada)
        ntab = 2 * g + 2
        # paper: m_i = H_h ~ (4/3) h B^2  -> L' ~ 8 h (4/3) h B^2
        Lp = 8 * hh * (hh * (4 * B) ** 2 // 12 + 1)
        Ln = 8 * hh * (hh * B + 1)
        paper = Lp ** ntab
        nuevo = Ln ** ntab
        c_p = max(10 / (2 * log2(Y) / (a * log2(n) / (0 if False else 1)) * 0 + 1), 0)
        # constante normalizada: alpha = d log2 n /(2 X_n), X_n = sqrt(n log2 n)
        Xn = (n * log2(n)) ** 0.5
        alpha = d * log2(n) / (2 * Xn)
        cp = max(10 / alpha, 6 / alpha + alpha / 2)
        cn = max(10 / alpha, 4 / alpha + alpha / 2)
        say("%5d %5d %5d %6d %7.2f %12.3e %12.3e %12.3e %9.4f %9.4f" %
            (n, a, d, g, log2(Y), paper, nuevo, paper / nuevo, cp, cn))
    say("")
    say("  (c_paper y c_nuevo son log2 T / X_n con alpha = d log2 n/(2 X_n);")
    say("   c_nuevo -> 5/sqrt(3) = %.6f ; con acceso a array en RAM: 2 sqrt(2) = %.6f)"
        % (5 / 3 ** 0.5, 2 * 2 ** 0.5))
    out.close()


if __name__ == "__main__":
    main()
