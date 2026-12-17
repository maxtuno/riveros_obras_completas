# -*- coding: utf-8 -*-
"""J_Q(A,2) exacto (mod P) en TODO el espacio de orbitas, con columnas al vuelo.

Uso: python h2_full.py A [Jmax] [primo]
Salida: h2_full_out.txt (append)
"""
import sys
import numpy as np
from ronda5_h2 import sparse_cols, orbit_map


def main():
    A = int(sys.argv[1])
    B = A * A + 1
    Jmax = int(sys.argv[2]) if len(sys.argv) > 2 else 6 * B
    P = int(sys.argv[3]) if len(sys.argv) > 3 else 1000000007
    reps, orb, m, N = orbit_map(A, 2)
    rep_de = {}
    for code in range(N):
        o = int(orb[code])
        if o not in rep_de or code < rep_de[o]:
            rep_de[o] = code
    sc = sparse_cols(A, 2, Jmax)
    e = np.ones(m, dtype=np.int64)
    basis = []
    J = None
    for j in sorted(sc):
        v = np.zeros(m, dtype=np.int64)
        for code, c in sc[j].items():
            if int(orb[code]) == int(orb[code]) and code == rep_de[int(orb[code])]:
                v[int(orb[code])] = c
        v %= P
        for (piv, b) in basis:
            f = int(v[piv])
            if f:
                v = (v - f * b) % P
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = int(nz[0])
            v = (v * pow(int(v[piv]), P - 2, P)) % P
            for k, (p2, b) in enumerate(basis):
                f = int(b[piv])
                if f:
                    basis[k] = (p2, (b - f * v) % P)
            basis.append((piv, v))
            basis.sort(key=lambda t: t[0])
            f = int(e[piv])
            if f:
                e = (e - f * v) % P
        if not e.any():
            J = j
            break
    MA = ((A - 1) ** 2 + 1) // 2
    print("A=%d B=%d m=%d P=%d -> J_Q(2)=%s  rango=%d" % (A, B, m, P, J, len(basis)))
    if J is not None:
        print("   J/B=%.3f J/(2B)=%.3f J/(2B*sqrt(ln2B))=%.3f J/m=%.4f  M(A)=%d"
              % (J / B, J / (2 * B), J / (2 * B * np.sqrt(np.log(2 * B))), J / m, MA))
        with open("h2_full_out.txt", "a", encoding="utf-8") as f:
            f.write("A=%d B=%d m=%d P=%d J_Q=%d J/B=%.3f J/(2B)=%.3f J/(2B*sqrt(ln2B))=%.3f "
                    "J/m=%.4f\n" % (A, B, m, P, J, J / B, J / (2 * B),
                                     J / (2 * B * np.sqrt(np.log(2 * B))), J / m))


if __name__ == "__main__":
    main()
