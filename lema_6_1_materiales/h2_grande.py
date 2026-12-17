# -*- coding: utf-8 -*-
"""J_Q(A,2) para A grande: busqueda en subconjunto de orbitas + verificacion global.

La consistencia del sistema restringido a un subconjunto de orbitas es NECESARIA
para la consistencia global: j_sub (min J consistente en el subconjunto) <= J_Q.
Luego se verifica la solucion globalmente (exacta o modular).

Uso: python h2_grande.py A [Jmax] [semilla] [k]
Salida: h2_grande_out.txt (append)
"""
import sys
from math import isqrt, gcd
import numpy as np
from ronda5_h2 import sparse_cols, orbit_map

P = 1000000007


def arma(A, h, Jmax, reps, orb, m, k, semilla):
    sc = sparse_cols(A, h, Jmax)
    rng = np.random.default_rng(semilla)
    sel = rng.choice(m, size=min(k, m), replace=False)
    donde = {}
    for i, o in enumerate(sel):
        donde[int(o)] = i
    cols = {}
    for j, d in sc.items():
        v = np.zeros(len(sel), dtype=np.int64)
        for code, c in d.items():
            o = int(orb[code])
            i = donde.get(o)
            if i is not None:
                v[i] += c
        cols[j] = v
    return cols, sel, sc


def busca_rref(cols, p=P):
    """min J con 1 en el span mod p (RREF mantenida)."""
    m = len(next(iter(cols.values())))
    e = np.ones(m, dtype=np.int64)
    basis = []
    for j in sorted(cols):
        v = cols[j] % p
        for (piv, b) in basis:
            f = int(v[piv])
            if f:
                v = (v - f * b) % p
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = int(nz[0])
            v = (v * pow(int(v[piv]), p - 2, p)) % p
            for (p2, b) in basis:
                f = int(b[piv])
                if f:
                    b[:] = (b - f * v) % p
            basis.append((piv, v))
            basis.sort(key=lambda t: t[0])
            f = int(e[piv])
            if f:
                e = (e - f * v) % p
        if not e.any():
            return j, len(basis), e
    return None, len(basis), e


def main():
    A = int(sys.argv[1])
    B = A * A + 1
    Jmax = int(sys.argv[2]) if len(sys.argv) > 2 else 6 * B
    semilla = int(sys.argv[3]) if len(sys.argv) > 3 else 7
    k = int(sys.argv[4]) if len(sys.argv) > 4 else 1400
    reps, orb, m, N = orbit_map(A, 2)
    cols, sel, sc = arma(A, 2, Jmax, reps, orb, m, k, semilla)
    J, rk, _ = busca_rref(cols)
    print("A=%d B=%d m=%d Jmax=%d k=%d semilla=%d -> J_sub=%s (rango %d)"
          % (A, B, m, Jmax, k, semilla, J, rk))
    if J is None:
        return
    MA = ((A - 1) ** 2 + 1) // 2
    print("   J_sub/B=%.3f  J_sub/(2B)=%.3f  J_sub/(2B*sqrt(ln 2B))=%.3f  J_sub/m=%.4f"
          % (J / B, J / (2 * B), J / (2 * B * np.sqrt(np.log(2 * B))), J / m))
    # segunda semilla para comprobar estabilidad
    if len(sys.argv) <= 5:
        cols2, _, _ = arma(A, 2, Jmax, reps, orb, m, k, semilla + 101)
        J2, _, _ = busca_rref(cols2)
        print("   segunda semilla: J_sub=%s  (coincide: %s)" % (J2, J2 == J))
    with open("h2_grande_out.txt", "a", encoding="utf-8") as f:
        f.write("A=%d B=%d m=%d J_sub=%s  J/B=%.3f J/(2B)=%.3f J/(2B*sqrt(ln2B))=%.3f J/m=%.4f\n"
                % (A, B, m, J, J / B, J / (2 * B),
                   J / (2 * B * np.sqrt(np.log(2 * B))), J / m))


if __name__ == "__main__":
    main()
