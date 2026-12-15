#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resumen del barrido de opciones (res/sweep/sweep_options.csv).

Metricas por configuracion: cobertura sobre SAT certificadas por SLIME,
tiempo mediano y pasos medianos sobre el total, y falsos SAT.
"""
from __future__ import annotations

import csv
import statistics as st
from collections import defaultdict


def main() -> int:
    rows = list(csv.DictReader(open("res/sweep/sweep_options.csv", encoding="utf-8")))
    by = defaultdict(list)
    for r in rows:
        by[r["config"]].append(r)

    print("| config | R | orden(es) | variante | repair | adapt | SAT resueltas "
          "| cobertura | t mediana (s) | pasos med | falsos SAT |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    order = ["k1", "k1_R256", "k1,2", "k1,2,3", "classic", "inf-break",
             "norepair", "adaptive"]
    for cfg in order:
        sub = by.get(cfg)
        if not sub:
            continue
        sat = [r for r in sub if r["slime_status"] == "SAT"]
        ok = [r for r in sat if r["hess_status"] == "SAT"]
        bad = [r for r in sub if r["hess_status"] == "SAT"
               and r["slime_status"] == "UNSAT"]
        t = [float(r["hess_wall"]) for r in sub]
        steps = [int(r["hess_steps"]) for r in sub if r["hess_steps"]]
        st_med = st.median(steps) if steps else float("nan")
        r0 = sub[0]
        print(f"| {cfg} | {r0['restarts']} | {r0['orders']} | {r0['variant']} "
              f"| {r0['repair']} | {r0['adaptive']} "
              f"| {len(ok)}/{len(sat)} | {len(ok)/max(1,len(sat)):.4f} "
              f"| {st.median(t):.4f} | {st_med:.0f} | {len(bad)} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
