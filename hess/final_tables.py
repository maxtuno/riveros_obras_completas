#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tablas finales del estudio (todas las instancias, R=2048)."""
from __future__ import annotations

import csv
import math
import statistics as st
from collections import Counter

rows = list(csv.DictReader(open("res/all/hess_all.csv", encoding="utf-8")))
ns = sorted({int(r["n"]) for r in rows})

print("### Tabla por n: HESS vs SLIME (R=2048)\n")
print("| n | inst | SLIME SAT | SLIME UNSAT | SLIME t.o. | HESS SAT | HESS de t.o. "
      "| HESS UNKNOWN | SLIME med (s) | HESS med SAT (s) | paso med |")
print("|" + "---|" * 11)
for n in ns:
    sub = [r for r in rows if int(r["n"]) == n]
    ss = sum(1 for r in sub if r["slime_status"] == "SAT")
    su = sum(1 for r in sub if r["slime_status"] == "UNSAT")
    stt = sum(1 for r in sub if r["slime_status"] == "TIMEOUT")
    hs = sum(1 for r in sub if r["hess_status"] == "SAT")
    hsts = sum(1 for r in sub if r["hess_status"] == "SAT"
               and r["slime_status"] == "TIMEOUT")
    hu = sum(1 for r in sub if r["hess_status"] == "UNKNOWN")
    sl = [float(r["slime_wall"]) for r in sub if r["slime_status"] == "SAT"]
    hh = [float(r["hess_wall"]) for r in sub if r["hess_status"] == "SAT"]
    steps = [int(r["hess_steps"]) for r in sub if r["hess_status"] == "SAT"]
    print(f"| {n} | {len(sub)} | {ss} | {su} | {stt} | {hs} | {hsts} | {hu} "
          f"| {st.median(sl):.4f} | {st.median(hh):.4f} | {st.median(steps):.0f} |")

print("\n### Global\n")
sat = [r for r in rows if r["hess_status"] == "SAT"]
unk = [r for r in rows if r["hess_status"] == "UNKNOWN"]
print("HESS SAT:", len(sat), " UNKNOWN:", len(unk))
print("verificados:", sum(1 for r in sat if r["hess_model_ok"] == "1"))
print("mediana pared HESS en SAT:", f"{st.median([float(r['hess_wall']) for r in sat]):.4f}")
print("max pared HESS en SAT:", f"{max(float(r['hess_wall']) for r in sat):.3f}")
print("mediana pared HESS en UNKNOWN:",
      f"{st.median([float(r['hess_wall']) for r in unk]):.4f}")
sl_sat = [r for r in rows if r["slime_status"] == "SAT"]
print("mediana pared SLIME en sus SAT:",
      f"{st.median([float(r['slime_wall']) for r in sl_sat]):.4f}")
ratios = [float(r["slime_wall"]) / float(r["hess_wall"])
          for r in sl_sat if r["hess_status"] == "SAT"]
print("ratio SLIME/HESS mediana:", f"{st.median(ratios):.2f}",
      " max:", f"{max(ratios):.0f}")
hard = [r for r in sl_sat if float(r["slime_wall"]) >= 1.0]
if hard:
    print("subconjunto duro (SLIME>=1s):", len(hard),
          "mediana SLIME", f"{st.median([float(r['slime_wall']) for r in hard]):.3f}",
          "mediana HESS", f"{st.median([float(r['hess_wall']) for r in hard]):.4f}",
          "ratio", f"{st.median([float(r['slime_wall'])/float(r['hess_wall']) for r in hard]):.1f}x")
print("pasos mediana en SAT:", f"{st.median([int(r['hess_steps']) for r in sat]):.0f}",
      "max:", max(int(r['hess_steps']) for r in sat))
print("reinicios usados max/min:", max(int(r['hess_restarts_used']) for r in sat),
      min(int(r['hess_restarts_used']) for r in sat))


def fit(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx, my = sum(lx) / n, sum(ly) / n
    num = sum((a - mx) * (b - my) for a, b in zip(lx, ly))
    den = sum((a - mx) ** 2 for a in lx)
    al = num / den
    c = math.exp(my - al * mx)
    ss_t = sum((b - my) ** 2 for b in ly)
    ss_r = sum((b - (math.log(c) + al * a)) ** 2 for a, b in zip(lx, ly))
    return al, c, 1 - ss_r / ss_t


idx = [i for i, n in enumerate(ns) if n <= 290]
steps_med = [st.median([int(r["hess_steps"]) for r in rows
                        if int(r["n"]) == n and r["hess_status"] == "SAT"]) for n in ns]
hess_t = [st.median([float(r["hess_sec"]) for r in rows
                     if int(r["n"]) == n and r["hess_status"] == "SAT"]) for n in ns]
slime_t = [st.median([float(r["slime_sec"]) for r in rows
                      if int(r["n"]) == n and r["slime_status"] == "SAT"]) for n in ns]
a1 = fit([ns[i] for i in idx], [steps_med[i] for i in idx])
a2 = fit([ns[i] for i in idx], [hess_t[i] for i in idx])
a3 = fit([ns[i] for i in idx], [slime_t[i] for i in idx])
print(f"\najuste pasos  ~ C n^a: a={a1[0]:.2f} C={a1[1]:.3g} R2={a1[2]:.3f}")
print(f"ajuste t_HESS ~ C n^b: b={a2[0]:.2f} C={a2[1]:.3g} R2={a2[2]:.3f}")
print(f"ajuste t_SLIME~ C n^c: c={a3[0]:.2f} C={a3[1]:.3g} R2={a3[2]:.3f}")
