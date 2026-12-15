#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprueba en el binario C que la variante inf-break con re-muestreo y SIN
presupuesto de movimientos no termina (Lema 5.9 del articulo: cada epoca
consta de exactamente un movimiento, y el numero de epocas no esta acotado).

Se usa una instancia UNSAT certificada por SLIME: no hay modelo, de modo que
el unico modo de terminar es agotar un presupuesto. Se ejecuta con tope de
10 s. Para no depender del reloj del sistema, el binario recibe --max-moves 0
(presupuesto desactivado) y --time-limit 0 (sin tope interno).

Uso: python test_infbreak_c.py
"""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

from paths import RES, hess_exe

EXE = hess_exe()


def pick_unsat() -> Path | None:
    cert = RES / "main" / "certify.csv"
    if not cert.exists():
        return None
    for row in csv.DictReader(cert.open(encoding="utf-8")):
        if row["slime_status"] == "UNSAT":
            return RES / "main" / "instances" / row["instance"]
    return None


def main() -> int:
    if not Path(EXE).exists():
        print(f"falta {EXE}: ejecutar desde la carpeta principal "
              f"gcc -O2 -std=c11 -Wall -Wextra -o hess_sat_c.exe hess_sat.c")
        return 2
    cnf = pick_unsat()
    if cnf is None or not cnf.exists():
        print("falta una instancia UNSAT certificada en hess/res/main/certify.csv")
        return 2
    print(f"instancia: {cnf}")
    cmd = [str(EXE), str(cnf), "--restarts", "1", "--seed", "1",
           "--orders", "1", "--variant", "inf-break", "--max-moves", "0",
           "--time-limit", "0"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        print("termino, codigo", p.returncode)
        print(p.stdout[-300:])
        print("[FALLO] inf-break sin presupuesto termino en C: revisar el Lema 5.9")
        return 1
    except subprocess.TimeoutExpired:
        print("[OK] inf-break con re-muestreo y max-moves=0 no termina en 10 s (C)")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
