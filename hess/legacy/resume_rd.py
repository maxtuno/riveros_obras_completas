#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resume rd_*.csv: radio de dificultad de hess_sat por densidad alpha."""
import csv
import statistics
import sys
from collections import defaultdict

path = sys.argv[1] if len(sys.argv) > 1 else "rd_n60.csv"
rows = list(csv.DictReader(open(path, encoding="utf-8")))
by = defaultdict(list)
for r in rows:
    by[float(r["alpha"])].append(r)

print(f'{"alpha":>7} {"dist":>7} {"m":>4} | hessSAT slimeSAT | mediana_t  max_t | FN  FP  reint')
for a in sorted(by):
    g = by[a]
    sat = [r for r in g if r["status"] == "SAT"]
    ts = [float(r["t_final"]) for r in sat if r["t_final"]]
    fn = sum(1 for r in g if r["status"] == "UNKNOWN" and r["slime"] == "SAT")
    fp = sum(int(r["fp"]) for r in g)
    re = sum(int(r["retried"]) for r in g)
    ss = sum(1 for r in g if r["slime"] == "SAT")
    med = f"{statistics.median(ts):8.3f}" if ts else "     n/a"
    mx = f"{max(ts):6.2f}" if ts else "   n/a"
    print(f'{a:7.3f} {float(g[0]["dist"]):+7.3f} {g[0]["m"]:>4} | '
          f'{len(sat)}/{len(g):<7} {ss}/{len(g):<7} | {med} {mx} | {fn:2d} {fp:2d} {re:3d}')