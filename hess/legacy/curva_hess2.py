#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Curva de crecimiento de HESS con reinicios amplios (2048) y 15 min/instancia.

Solo HESS. 3-CNF uniforme en el umbral alpha=4.267. SolverConfig con
restarts=2048 (configuracion del usuario) y time_limit=900 s; con tantos
reinicios, el reloj es el limite activo real. Parada anticipada: si una
instancia no resuelve, se detiene la prueba. CSV incremental con flush.

Uso:
  python curva_hess2.py --ns 500 --tlimit 900 --restarts 2048 --out curva2.csv
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

from generador_cnf import generate_instance, render_dimacs
from hess_sat import SolverConfig, parse_dimacs, solve, verify_sat

HEADER = ("n", "alpha", "m", "rep", "seed", "restarts", "status", "t_wall",
          "steps", "satisfied", "fp", "nota")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ns", type=int, nargs="+", required=True)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--alpha", type=float, default=4.267)
    ap.add_argument("--tlimit", type=float, default=900.0)
    ap.add_argument("--restarts", type=int, default=2048)
    ap.add_argument("--seed0", type=int, default=1010000)
    ap.add_argument("--out", type=str, default="curva2.csv")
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
            path = f"cv2_{n}_{rep}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            cnf = parse_dimacs(text)

            config = SolverConfig(
                orders=(1, 2),
                restarts=args.restarts,
                seed=seed,
                variant="inf",
                use_repair=True,
                adaptive=False,
                time_limit=args.tlimit,
            )
            started = time.perf_counter()
            result = solve(cnf, config)
            elapsed = time.perf_counter() - started
            fp = result.status == "SAT" and not verify_sat(cnf, result.assignment)

            nota = ""
            if result.status != "SAT":
                nota = "stop:no_resolvio_en_T"
            writer.writerow((n, args.alpha, m, rep, seed, args.restarts,
                             result.status, round(elapsed, 3), result.steps,
                             result.best_satisfied, int(fp), nota))
            fh.flush()
            print(f"n={n:5d} m={m:5d} rep={rep} seed={seed} restarts={args.restarts} | "
                  f"{result.status:7s} t={elapsed:8.2f}s pasos={result.steps:11d} "
                  f"sat={result.best_satisfied}/{cnf.m} fp={int(fp)} {nota}",
                  flush=True)

            if result.status != "SAT":
                print(f"# PARADA: n={n} no resolvio en {args.tlimit}s "
                      f"con restarts={args.restarts}; se detiene la prueba.",
                      flush=True)
                fh.close()
                return 0
    fh.close()
    print(f"# CSV: {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())