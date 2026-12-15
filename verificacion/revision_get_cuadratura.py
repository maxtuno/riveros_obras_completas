# -*- coding: utf-8 -*-
"""Revision de pares de GET: auditoria numerica independiente.

Reproduce las comprobaciones citadas en PEER_REVIEW.md, entrada 16:

  (i)   W(conv PARITY^n) por cuadratura de Simpson frente a la Tabla del documento;
  (ii)  la identidad de n=2: int_0^inf erfc(t/sqrt2)^2 dt = 2(2-sqrt2)/sqrt(2pi);
  (iii) la asintotica W = n - pi/(2n) + pi/(2n^2) + O(n^-3) (residuo n^3 acotado);
  (iv)  la normalizacion W(segmento)=longitud y el contraste con sqrt(2/pi);
  (v)   la dominacion erfc(x) <= exp(-x^2) usada en la prueba de Cor. 5.6;
  (vi)  el rango de 1_{PARITY^n} por aplanamiento (Teorema 5.8(b));
  (vii) la factorizacion 1_{PARITY^n} = (1^{otimes n} - h^{otimes n})/2;
  (viii) la violacion de cuatro puntos del cuadrado de Hamming.

Ejecutar:  python verificacion/revision_get_cuadratura.py
"""
import math
from fractions import Fraction

SQRT2 = math.sqrt(2.0)
SQRT2PI = math.sqrt(2.0 * math.pi)


def tail_integral(n, N=400000, T=12.0):
    """int_0^T erfc(t/sqrt2)^n dt por Simpson (N par)."""
    h = T / N
    s = math.erfc(0.0) ** n + math.erfc(T / SQRT2) ** n
    for k in range(1, N):
        t = k * h
        s += (4.0 if k % 2 else 2.0) * (math.erfc(t / SQRT2) ** n)
    return s * h / 3.0


def W_parity(n):
    return n - (SQRT2PI / 2.0) * tail_integral(n)


def parity_indicator(n):
    out = {}
    for k in range(1 << n):
        bits = tuple((k >> (n - 1 - i)) & 1 for i in range(n))
        if sum(bits) % 2 == 1:
            out[bits] = 1
    return out


def flatten(A, n, k):
    dim_l, dim_r = 1 << k, 1 << (n - k)
    M = [[0] * dim_r for _ in range(dim_l)]
    for bits, val in A.items():
        i = int(''.join(map(str, bits[:k])), 2)
        j = int(''.join(map(str, bits[k:])), 2)
        M[i][j] += val
    return M


def rank_frac(M):
    M = [[Fraction(x) for x in row] for row in M]
    rows, cols = len(M), len(M[0])
    r = 0
    for c in range(cols):
        piv = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = M[r][c]
        M[r] = [x / inv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == rows:
            break
    return r


def main():
    print("(i) W(conv PARITY^n) por cuadratura frente a la Tabla del documento")
    tabla = {2: 1.414214, 4: 3.671529, 6: 5.770091, 8: 7.822769,
             10: 9.855678, 12: 11.878226}
    for n, wtab in tabla.items():
        w = W_parity(n)
        print("  n=%2d  W=%.6f  tabla=%.6f  |d|=%.1e  n(n-W)=%.5f"
              % (n, w, wtab, abs(w - wtab), n * (n - w)))

    print("(ii) identidad de n=2")
    lhs = tail_integral(2)
    rhs = 2.0 * (2.0 - SQRT2) / SQRT2PI
    print("  lhs=%.12f  rhs=%.12f  |d|=%.1e" % (lhs, rhs, abs(lhs - rhs)))
    print("  W(PARITY^2)=%.12f  sqrt(2)=%.12f" % (W_parity(2), SQRT2))
    print("  W(PARITY^1)=%.2e" % W_parity(1))

    print("(iii) asintotica: n^3 * (W - [n - pi/(2n) + pi/(2n^2)])")
    for n in (12, 20, 40, 80, 160):
        w = W_parity(n)
        a2 = n - math.pi / (2 * n) + math.pi / (2 * n * n)
        print("  n=%3d  n(n-W)=%.5f  n^3*residuo=%.4f" % (n, n * (n - w), (w - a2) * n ** 3))

    print("(iv) normalizacion")
    print("  E[G^+]=1/sqrt(2pi)=%.9f ; con sqrt(2pi): W(seg L=1)=%.9f"
          % (1.0 / SQRT2PI, SQRT2PI * (1.0 / SQRT2PI)))
    print("  con sqrt(2/pi): W(seg L=1)=%.9f = 1/pi = %.9f"
          % (math.sqrt(2 / math.pi) * (1.0 / SQRT2PI), 1 / math.pi))

    print("(v) dominacion erfc(x) <= exp(-x^2)")
    worst = max((math.erfc(x) - math.exp(-x * x), x)
                for x in [i / 200.0 for i in range(0, 2001)])
    print("  max(erfc(x)-exp(-x^2)) = %.2e en x=%.3f" % worst)

    print("(vi) rango de 1_{PARITY^n} por aplanamiento (Teorema 5.8(b))")
    for n in (2, 3, 5):
        A = parity_indicator(n)
        ranks = [rank_frac(flatten(A, n, k)) for k in range(1, n)]
        print("  n=%d  rangos=%s  max=%d" % (n, ranks, max(ranks)))

    print("(vii) factorizacion (1^{otimes n} - h^{otimes n})/2")
    for n in (1, 2, 3, 4):
        A = parity_indicator(n)
        ok = True
        for k in range(1 << n):
            bits = tuple((k >> (n - 1 - i)) & 1 for i in range(n))
            prod = 1
            for b in bits:
                prod *= (1 - 2 * b)
            if int(Fraction(1 - prod, 2)) != A.get(bits, 0):
                ok = False
        print("  n=%d  identidad exacta: %s" % (n, ok))

    print("(viii) cuadrado de Hamming: 4+4 > 1+1+1+1 ->", 4 + 4 > 1 + 1 + 1 + 1)


if __name__ == "__main__":
    main()
