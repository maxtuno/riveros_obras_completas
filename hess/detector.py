#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Efecto de R sobre cobertura, coste y separacion UNSAT/SAT no resuelta.

Lee res/sweep/sweep_restarts.csv. Para cada R informa:

  * cobertura sobre las SAT certificadas por SLIME,
  * tiempo mediano (todas las instancias),
  * para las ejecuciones que terminan en UNKNOWN: distribucion de
    rho = best_hits / restarts_used y de deficit, separada por si SLIME
    certifica la instancia UNSAT o SAT.

La estadistica rho mide la concentracion de los reinicios en el mejor valor
alcanzado: rho = 1 significa que TODOS los reinicios acaban en el mismo
maximo (comportamiento esperado en una instancia insatisfacible, donde el
optimo de MAX-3SAT es una propiedad de la instancia y no de la trayectoria).

Uso: python rcurve.py
"""
from __future__ import annotations

import csv
import statistics as st
from collections import defaultdict


def main() -> int:
    rows = list(csv.DictReader(open("res/sweep/sweep_restarts.csv", encoding="utf-8")))
    by_r = defaultdict(list)
    for r in rows:
        by_r[int(r["restarts"])].append(r)

    print("## Cobertura y coste\n")
    print("| R | SAT resueltas | cobertura | t mediana (s) | t max (s) | pasos med |")
    print("|---|---|---|---|---|---|")
    for R in sorted(by_r):
        sub = by_r[R]
        sat = [r for r in sub if r["slime_status"] == "SAT"]
        ok = [r for r in sat if r["hess_status"] == "SAT"]
        t = [float(r["hess_wall"]) for r in sub]
        steps = [int(r["hess_steps"]) for r in sub if r["hess_steps"]]
        print(f"| {R} | {len(ok)}/{len(sat)} | {len(ok)/max(1,len(sat)):.4f} "
              f"| {st.median(t):.4f} | {max(t):.4f} | {st.median(steps):.0f} |")

    print("\n## Ejecuciones UNKNOWN: separacion por rho = best_hits/restarts_used\n")
    print("| R | grupo | casos | rho min | rho p25 | rho mediana | rho p75 | rho max "
          "| deficit med |")
    print("|---|---|---|---|---|---|---|---|---|")
    for R in sorted(by_r):
        sub = [r for r in by_r[R] if r["hess_status"] == "UNKNOWN"]
        for grp in ("SAT", "UNSAT", "TIMEOUT"):
            g = [r for r in sub if r["slime_status"] == grp]
            if not g:
                continue
            rho = sorted(int(r["hess_best_hits"]) / max(1, int(r["hess_restarts_used"]))
                         for r in g)

            def q(p):
                k = (len(rho) - 1) * p
                lo = int(k)
                hi = min(lo + 1, len(rho) - 1)
                return rho[lo] + (rho[hi] - rho[lo]) * (k - lo)

            print(f"| {R} | {grp} | {len(g)} | {rho[0]:.4f} | {q(0.25):.4f} "
                  f"| {st.median(rho):.4f} | {q(0.75):.4f} | {rho[-1]:.4f} "
                  f"| {st.median([int(r['hess_deficit']) for r in g]):.0f} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
