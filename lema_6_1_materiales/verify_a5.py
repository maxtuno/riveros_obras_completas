# -*- coding: utf-8 -*-
"""J_Z(A,1) exacto: existe solucion ENTERA?  HNF entera (sin sympy).

v esta en el Z-span de las columnas  <=>  reduciendo v modulo la HNF por filas
de la matriz (filas = columnas) se obtiene 0.

Uso: python verify_a5.py A [Jmax]
Salida: verify_a5_out.txt (append)
"""
import sys
from math import isqrt, gcd
import numpy as np

P = 1000000007


def hnf_filas(rows):
    """HNF por filas (estilo Hermite, pivotes positivos). rows: lista de listas de int."""
    R = [list(r) for r in rows]
    if not R:
        return R
    m = len(R[0])
    r = 0
    for c in range(m):
        # eliminar por gcd en la columna c desde la fila r
        while True:
            nz = [i for i in range(r, len(R)) if R[i][c] != 0]
            if not nz:
                break
            if len(nz) == 1:
                i = nz[0]
                if R[i][c] < 0:
                    R[i] = [-x for x in R[i]]
                if i != r:
                    R[r], R[i] = R[i], R[r]
                break
            # combinar dos filas para reducir
            i, j = nz[0], nz[1]
            if abs(R[i][c]) < abs(R[j][c]):
                i, j = j, i
            q = R[i][c] // R[j][c]
            R[i] = [a - q * b for a, b in zip(R[i], R[j])]
        if r < len(R) and R[r][c] != 0:
            # limpiar las filas por encima del pivote
            for i in range(r):
                if R[i][c] != 0:
                    q = R[i][c] // R[r][c]
                    R[i] = [a - q * b for a, b in zip(R[i], R[r])]
            r += 1
            if r == len(R):
                break
    return [row for row in R if any(row)]


def reduce_mod(H, v, m):
    v = list(v)
    for row in H:
        piv = next((i for i in range(m) if row[i] != 0), None)
        if piv is None:
            continue
        d = row[piv]
        if d < 0:
            row = [-x for x in row]
            d = -d
        q = v[piv] // d
        if q:
            v = [a - q * b for a, b in zip(v, row)]
    return v


def cols_rep(A, Jmax):
    """a_j en el representante de cada orbita (conteo por clase)."""
    B = A * A + 1
    cur = {}
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        vv = v * v
        wmax = isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            d = cur.setdefault(j, {})
            d[z] = d.get(z, 0) + 1
    seen = bytearray(B)
    orb = [0] * B
    reps = []
    for z in range(B):
        if seen[z]:
            continue
        o = len(reps)
        reps.append(z)
        c = z
        while not seen[c]:
            seen[c] = 1
            orb[c] = o
            c = (A * c) % B
    m = len(reps)
    cols = {}
    for j, d in cur.items():
        # valor por CLASE en el representante de cada orbita
        cols[j] = [d.get(reps[o], 0) for o in range(m)]
    return cols, m


def main():
    A = int(sys.argv[1])
    B = A * A + 1
    Jmax = int(sys.argv[2]) if len(sys.argv) > 2 else int(1.5 * B) + 20
    cols, m = cols_rep(A, Jmax)
    js = sorted(cols)
    out = open("verify_a5_out.txt", "a", encoding="utf-8")
    hallado = None
    for J in js:
        rows = [cols[j] for j in js if j <= J]
        H = hnf_filas(rows)
        v = reduce_mod(H, [1] * m, m)
        if not any(v):
            hallado = J
            break
    with open("verify_a5_out.txt", "a", encoding="utf-8") as f:
        f.write("A=%d B=%d m=%d Jmax=%d -> J_Z (entero, HNF) = %s\n"
                % (A, B, m, Jmax, hallado))
    print("A=%d B=%d m=%d -> J_Z=%s" % (A, B, m, hallado))


if __name__ == "__main__":
    main()
