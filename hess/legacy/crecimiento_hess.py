#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Curva de crecimiento implicito de HESS: tiempo/pasos vs n en 3-SAT plantado.

Diseno:
  * Instancias 3-CNF con modelo plantado en el umbral (alpha = m/n por
    defecto 4.267): SAT por construccion, regimen dificil para busqueda local.
  * hess_sat portfolio con limite de tiempo T (por defecto 60 s).
  * Metricas: wall-clock hasta SAT, pasos totales del portfolio, y fraccion
    censurada (UNKNOWN = no resolvio en T).
  * CSV incremental (append + flush) para resistir cortes del proceso.

Uso:
  python crecimiento_hess.py --ns 300 --reps 2 --tlimit 60 --out crec.csv
  python crecimiento_hess.py --ns 500 600 --reps 2 --tlimit 60 --out crec.csv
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
          "satisfied", "fp")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ns", type=int, nargs="+", required=True)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--alpha", type=float, default=4.267)
    ap.add_argument("--tlimit", type=float, default=60.0)
    ap.add_argument("--seed0", type=int, default=980000)
    ap.add_argument("--out", type=str, default="crecimiento.csv")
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
            inst = generate_instance(
                n=n, m=m, width_min=3, width_max=3, seed=seed, planted=True
            )
            text = render_dimacs(inst)
            path = f"crec_{n}_{rep}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            cnf = parse_dimacs(text)

            started = time.perf_counter()
            result = portfolio_solve(
                cnf, PortfolioConfig(seed=seed, time_limit=args.tlimit)
            )
            elapsed = time.perf_counter() - started
            fp = result.status == "SAT" and not verify_sat(cnf, result.assignment)
            # sanity del modelo plantado (debe satisfechar la instancia)
            plantado_ok = None
            if inst.model is not None:
                plantado_ok = cnf.satisfied_count(
                    [int(b) for b in inst.model]
                ) == cnf.m

            writer.writerow((n, args.alpha, m, rep, seed, result.status,
                             round(elapsed, 3), result.steps,
                             result.best_satisfied, int(fp)))
            fh.flush()
            print(f"n={n:5d} m={m:5d} rep={rep} seed={seed} | "
                  f"{result.status:7s} t={elapsed:7.2f}s pasos={result.steps:9d} "
                  f"sat={result.best_satisfied}/{cnf.m} fp={int(fp)} "
                  f"plantado_ok={plantado_ok}")
    fh.close()
    print(f"# CSV: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())