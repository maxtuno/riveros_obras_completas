#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resumen de la extension (res/ext/ext.csv)."""
from __future__ import annotations

import csv
import statistics as st
import sys
from pathlib import Path


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("res/ext/ext.csv")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    ns = sorted({int(r["n"]) for r in rows})
    print("| n | instancias | resueltas | fraccion | mediana (s) | mediana pasos |")
    print("|---|---|---|---|---|---|")
    for n in ns:
        sub = [r for r in rows if int(r["n"]) == n]
        ok = [r for r in sub if r["hess_status"] == "SAT"]
        t = [float(r["hess_wall"]) for r in ok]
        s = [int(r["hess_steps"]) for r in ok]
        print(f"| {n} | {len(sub)} | {len(ok)} | {len(ok)/len(sub):.2f} "
              f"| {st.median(t):.4f} | {st.median(s):.0f} |" if ok
              else f"| {n} | {len(sub)} | 0 | 0.00 | - | - |")
    bad = [r for r in rows if r["hess_model_ok"] == "0"]
    print(f"\nmodelos invalidos: {len(bad)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
