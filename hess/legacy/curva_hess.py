#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Curva de crecimiento de HESS con presupuesto amplio (15 min/instancia).

Solo HESS (sin slime). Instancias 3-CNF uniforme en el umbral alpha=4.267.
Para cada n: portfolio_solve con time_limit=T (por defecto 900 s).
Parada anticipada: si una instancia NO resuelve (UNKNOWN), se detiene la
prueba (criterio del usuario). CSV incremental con flush.

Uso:
  python curva_hess.py --ns 500 600 800 1000 --tlimit 900 --out curva900.csv
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat

HEADER = ("n", "alpha", "m", "rep", "seed", "status", "t_wall", "steps",
          "satisfied", "fp", "nota")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ns", type=int, nargs="+", required=True)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--alpha", type=float, default=4.267)
    ap.add_argument("--tlimit", type=float, default=900.0)
    ap.add_argument("--seed0", type=int, default=998000)
    ap.add_argument("--out", type=str, default="curva900.csv")
    args = ap.parse_args(argv)

    out = Path(args.out)
    new_file = not out.exists()
    fh = open(out, "a", newline="", encoding="utf-8")
    writer = csv.writer(fh)
    if new_file:
        writer.writerow(HEADER)
        fh.flush()

    for n in args.ns:
        m = round(args.alpha * n)
        for rep in range(args.reps):
            seed = args.seed0 + n * 10 + rep
            inst = generate_instance(n=n, m=m, width_min=3, width_max=3,
                                     seed=seed)
            text = render_dimacs(inst)
            path = f"cv_{n}_{rep}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            cnf = parse_dimacs(text)

            started = time.perf_counter()
            result = portfolio_solve(
                cnf, PortfolioConfig(seed=seed, time_limit=args.tlimit)
            )
            elapsed = time.perf_counter() - started
            fp = result.status == "SAT" and not verify_sat(cnf, result.assignment)

            nota = ""
            if result.status != "SAT":
                nota = "stop:no_resolvio_en_T"
            writer.writerow((n, args.alpha, m, rep, seed, result.status,
                             round(elapsed, 3), result.steps,
                             result.best_satisfied, int(fp), nota))
            fh.flush()
            print(f"n={n:5d} m={m:5d} rep={rep} seed={seed} | "
                  f"{result.status:7s} t={elapsed:8.2f}s pasos={result.steps:10d} "
                  f"sat={result.best_satisfied}/{cnf.m} fp={int(fp)} {nota}",
                  flush=True)

            if result.status != "SAT":
                print(f"# PARADA: n={n} no resolvio en {args.tlimit}s; "
                      "se detiene la prueba (criterio del usuario).", flush=True)
                fh.close()
                return 0
    fh.close()
    print(f"# CSV: {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())