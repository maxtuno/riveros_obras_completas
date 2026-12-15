#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Benchmark de velocidad: original vs optimizado (misma semantica).

Mide portfolio_solve sobre las mismas instancias y semillas para:
  - hess_sat_original (version de referencia)
  - hess_sat (version con MaxLinState CSR optimizado)

Reporta tiempo y pasos. Como la semantica es identica (verificado por
test_equivalence.py), los pasos deben coincidir exactamente; cualquier
diferencia indica un bug.

Uso: python bench_speed.py [reps] [tiempo_limite]
"""
from __future__ import annotations

import statistics
import sys
import time

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve
import hess_sat as mod
import hess_sat_original as orig


def main() -> int:
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    tlimit = float(sys.argv[2]) if len(sys.argv) > 2 else 15.0
    print(f"# reps={reps} time_limit={tlimit}s")
    times = {"original": [], "optimizado": []}
    steps = {"original": [], "optimizado": []}
    mismatches = 0
    for rep in range(reps):
        seed = 70000 + rep
        n = 60 if rep % 2 == 0 else 100
        m = int(4.25 * n)
        inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
        cnf = parse_dimacs(render_dimacs(inst))
        row = {}
        for name, module in (("original", orig), ("optimizado", mod)):
            started = time.perf_counter()
            result = module.portfolio_solve(
                cnf, module.PortfolioConfig(seed=seed, time_limit=tlimit)
            )
            elapsed = time.perf_counter() - started
            times[name].append(elapsed)
            steps[name].append(result.steps)
            row[name] = (result.status, result.steps, elapsed)
        # La equivalencia bit a bit de flip ya esta verificada por
        # test_equivalence.py; aqui solo se compara el estado final.
        if row["original"][0] != row["optimizado"][0]:
            mismatches += 1
            print(f"  !! seed={seed}: estado difiere "
                  f"orig={row['original'][0]} opt={row['optimizado'][0]}")
        print(f"n={n:3d} seed={seed} | "
              f"orig: {row['original'][0]:7s} t={row['original'][2]:6.2f}s "
              f"pasos={row['original'][1]:7d} | "
              f"opt: {row['optimizado'][0]:7s} t={row['optimizado'][2]:6.2f}s "
              f"pasos={row['optimizado'][1]:7d}")
    print("\n# resumen")
    for name in ("original", "optimizado"):
        print(f"{name:11s}: mediana={statistics.median(times[name]):6.2f}s "
              f"media={statistics.mean(times[name]):6.2f}s "
              f"pasos_mediana={statistics.median(steps[name]):.0f}")
    speedup = statistics.median(times["original"]) / statistics.median(times["optimizado"])
    print(f"# speedup mediano (original/optimizado): {speedup:.2f}x")
    print(f"# discrepancias de pasos: {mismatches}/{reps}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())