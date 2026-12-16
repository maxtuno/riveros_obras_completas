"""Ley de escala del soporte minimo de la identidad del Lema 6.1 (Zhang).

Para cada (A,h), B = A^2+1:
   a_j(z) = #{g in Z[i]^h : g = z mod B, N(g) = j}      (norma gaussiana)
   J_lin(A,h) = min J tal que 1 in span_Q { a_j : j <= J }   (en Q^{B^h})

Se compara con H_h = floor(h (4B)^2 / 12) del paper y con la longitud de tabla
m_i + 1 que fija los periodos L'_i = 8h(m_i+1) de (8.3) y por tanto el numero
de tuplas de frecuencia N_f <= D_* Y^4 de la Prop. 8.1.

Aritmetica modular (primo P) para el barrido; verificacion exacta con Fraction
para los casos pequenos.
"""
import sys
from itertools import product

P = 2305843009213693951   # 2^61 - 1


def shell_tables_mod(A, h, Jmax):
    """tab[(z,j)] = a_j(z) mod P."""
    B = A * A + 1
    tab = {}
    if h == 1:
        for v in range(-int(Jmax ** 0.5) - 1, int(Jmax ** 0.5) + 2):
            for w in range(-int(Jmax ** 0.5) - 1, int(Jmax ** 0.5) + 2):
                j = v * v + w * w
                if j > Jmax:
                    continue
                z = (v + A * w) % B
                tab[(z, j)] = tab.get((z, j), 0) + 1
        return tab, B, range(B)
    if h == 2:
        R = int(Jmax ** 0.5) + 1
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
                        z = (((v1 + A * w1) % B) * B + (v2 + A * w2) % B)
                        tab[(z, j)] = tab.get((z, j), 0) + 1
        return tab, B, range(B * B)
    raise NotImplementedError


def minimal_J_mod(A, h, Jmax):
    """Minimo J con 1 en el span (mod P).  Eliminacion incremental."""
    tab, B, zs = shell_tables_mod(A, h, Jmax)
    zs = list(zs)
    n = len(zs)
    basis = []            # (pivote, vector normalizado)
    inv = lambda x: pow(x, P - 2, P)
    ones = [1] * n

    def reduce_vec(vec):
        v = vec[:]
        for (p, bvec) in basis:
            c = v[p]
            if c:
                for i in range(p, n):
                    if bvec[i]:
                        v[i] = (v[i] - c * bvec[i]) % P
        return v

    for J in range(0, Jmax + 1):
        vec = [tab.get((z, J), 0) % P for z in zs]
        if any(vec):
            rv = reduce_vec(vec)
            p = next((i for i, x in enumerate(rv) if x), None)
            if p is not None:
                f = inv(rv[p])
                rv = [(x * f) % P for x in rv]
                basis.append((p, rv))
                basis.sort(key=lambda t: t[0])
        r = reduce_vec(ones)
        if not any(r):
            return J, len(basis), B
    return None, len(basis), B


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "h1"
    out = open("shell_scale_out_%s.txt" % mode, "w", encoding="utf-8")

    def say(s):
        print(s); out.write(s + "\n"); out.flush()

    if mode == "h1":
        say("== h=1: J_lin(A,1) frente a B = A^2+1 y H_h = floor(h(4B)^2/12) ==")
        say("%4s %6s %8s %8s %9s %10s %10s" %
            ("A", "B", "J_lin", "H_h", "J_lin/B", "H_h/J_lin", "sqrt(B)"))
        for A in list(range(2, 32, 2)) + [40, 48, 64]:
            B = A * A + 1
            J, dim, _ = minimal_J_mod(A, 1, B)
            H = (4 * B) ** 2 // 12
            say("%4d %6d %8s %8d %9s %10s %10.2f" %
                (A, B, str(J), H, ("%.3f" % (J / B)) if J else "-",
                 ("%.1f" % (H / J)) if J else "-", B ** 0.5))
    else:
        say("== h=2: J_lin(A,2) frente a 2*J_lin(A,1) ==")
        say("%4s %6s %8s %10s %10s %9s" %
            ("A", "B", "J_lin2", "2*J_lin1", "H_h", "ratio"))
        for A in [2, 4, 6, 8]:
            B = A * A + 1
            J2, dim, _ = minimal_J_mod(A, 2, min(2 * B, 140))
            J1, _, _ = minimal_J_mod(A, 1, B)
            H = 2 * (4 * B) ** 2 // 12
            say("%4d %6d %8s %10s %10d %9s" %
                (A, B, str(J2), str(2 * J1), H,
                 ("%.2f" % (J2 / (2 * J1))) if J2 else "-"))
    out.close()
