#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figuras en ingles para el README principal (SVG).

Genera, a partir de los mismos CSV que el articulo y con las mismas series,
las versiones SVG con etiquetas en ingles de las figuras del estudio:

  figs/fig_tiempo_en.svg    tiempo mediano hasta el modelo: SLIME vs HESS
  figs/fig_pasos_en.svg     pasos medianos de HESS y ajuste C n^alpha
  figs/fig_restarts_en.svg  cobertura y tasa de falsos UNSAT del detector vs R
  figs/fig_T_en.svg         histograma de reinicios necesarios T

Son las mismas cifras que las figuras 1-4 del articulo (HESS.tex /
HESS_EN.tex); solo cambian las etiquetas y el formato (SVG para Markdown).

Uso: python figs_readme.py
"""
from __future__ import annotations

import csv
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

from figs_hist import hist, svg_bars
from paths import FIGS, RES
from plots import plot_svg


def fit(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx, my = sum(lx) / n, sum(ly) / n
    al = (sum((a - mx) * (b - my) for a, b in zip(lx, ly))
          / sum((a - mx) ** 2 for a in lx))
    c = math.exp(my - al * mx)
    ss_t = sum((b - my) ** 2 for b in ly)
    ss_r = sum((b - (math.log(c) + al * a)) ** 2 for a, b in zip(lx, ly))
    return al, c, 1 - ss_r / ss_t


def main() -> int:
    rows = list(csv.DictReader((RES / "all" / "hess_all.csv").open(encoding="utf-8")))
    ns = sorted({int(r["n"]) for r in rows})
    sl, hs, steps, hsec, ssec = [], [], [], [], []
    for n in ns:
        sub = [r for r in rows if int(r["n"]) == n]
        sl.append(st.median([float(r["slime_wall"]) for r in sub
                             if r["slime_status"] == "SAT"]))
        hs.append(st.median([float(r["hess_wall"]) for r in sub
                             if r["hess_status"] == "SAT"]))
        steps.append(st.median([int(r["hess_steps"]) for r in sub
                                if r["hess_status"] == "SAT"]))
        hsec.append(st.median([float(r["hess_sec"]) for r in sub
                               if r["hess_status"] == "SAT"]))
        ssec.append(st.median([float(r["slime_sec"]) for r in sub
                               if r["slime_status"] == "SAT"]))

    plot_svg(FIGS / "fig_tiempo_en.svg",
             [dict(name="SLIME (CDCL, 1 thread)", xs=ns, ys=sl, color="#c0392b"),
              dict(name="HESS-C (R=2048, order 1)", xs=ns, ys=hs, color="#1f6fb2")],
             "n (variables)", "median wall-clock time (s)",
             "624 hard random 3-SAT instances, r=4.267: time to verified model",
             logy=True)
    print("escrito figs/fig_tiempo_en.svg")

    idx = [i for i, n in enumerate(ns) if n <= 290]
    a, c, r2 = fit([ns[i] for i in idx], [steps[i] for i in idx])
    plot_svg(FIGS / "fig_pasos_en.svg",
             [dict(name="median steps (HESS-C)", xs=ns, ys=steps, color="#1f6fb2"),
              dict(name=f"fit C n^{a:.2f}", xs=[ns[i] for i in idx],
                   ys=[c * (ns[i] ** a) for i in idx],
                   color="#e67e22", dash=True)],
             "n (variables)", "steps (evaluated flips), median",
             "Empirical growth of HESS-C", logy=True, xlog=True)
    print(f"escrito figs/fig_pasos_en.svg  (pasos ~ {c:.3g} n^{a:.2f}, R2={r2:.3f})")

    sw = list(csv.DictReader((RES / "sweep" / "sweep_restarts.csv").open(encoding="utf-8")))
    byR = defaultdict(list)
    for r in sw:
        byR[int(r["restarts"])].append(r)
    Rs, cov, err = [], [], []
    for R in sorted(byR):
        sub = byR[R]
        sat = [r for r in sub if r["slime_status"] == "SAT"]
        ok = sum(1 for r in sat if r["hess_status"] == "SAT")
        unk = [r for r in sub if r["hess_status"] == "UNKNOWN"]
        sato = sum(1 for r in unk if r["slime_status"] == "SAT")
        uns = sum(1 for r in unk if r["slime_status"] == "UNSAT")
        Rs.append(R)
        cov.append(ok / len(sat))
        err.append((sato / (sato + uns)) if (sato + uns) else 0.0)
    plot_svg(FIGS / "fig_restarts_en.svg",
             [dict(name="P(model | SAT)", xs=Rs, ys=cov, color="#1f6fb2"),
              dict(name="false-UNSAT rate of the detector", xs=Rs, ys=err,
                   color="#c0392b")],
             "R (restarts)", "probability",
             "Coverage and detector error vs R (624 instances)",
             logy=False, xlog=True)
    print("escrito figs/fig_restarts_en.svg")

    T = [int(r["hess_restarts_used"]) for r in rows
         if r["hess_status"] == "SAT" and r["slime_status"] == "SAT"]
    counts = hist(T)
    svg_bars(FIGS / "fig_T_en.svg", counts,
             "Restarts needed T to reach the model (296 SAT instances)",
             "T (restarts)", "instances")
    print(f"escrito figs/fig_T_en.svg  (median T={st.median(T):.0f}, "
          f"max T={max(T)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
