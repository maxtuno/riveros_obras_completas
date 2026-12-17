# -*- coding: utf-8 -*-
"""J_Z(A,2) exacto por HNF entera (filas = columnas). Lento: usar con paciencia.

Uso: python jz_h2_hnf.py A J0 J1      busca el menor J en [J0,J1] con 1 en el Z-span
Salida: jz_h2_hnf_out.txt (append, con flush)
"""
import sys
import time
import verify_a5 as V
from jz_h2_fast import cols_clase


def main():
    A = int(sys.argv[1])
    J0 = int(sys.argv[2])
    J1 = int(sys.argv[3])
    cols, m = cols_clase(A, 2, J1)
    js = [j for j in sorted(cols) if any(cols[j])]
    print("A=%d m=%d  j no nulos: %d  (J de %d a %d)" % (A, m, len(js), js[0], js[-1]))
    for J in js:
        if J < J0:
            continue
        t0 = time.time()
        rows = [cols[j] for j in js if j <= J]
        H = V.hnf_filas(rows)
        v = V.reduce_mod(H, [1] * m, m)
        ok = not any(v)
        line = "A=%d J=%d ncol=%d  entero=%s  (%.1fs)" % (A, J, len(rows), ok, time.time() - t0)
        print(line, flush=True)
        with open("jz_h2_hnf_out.txt", "a", encoding="utf-8") as f:
            f.write(line + "\n")
        if ok:
            break


if __name__ == "__main__":
    main()
