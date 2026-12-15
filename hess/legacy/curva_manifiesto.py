#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Curva de HESS sobre instancias SAT validadas por slime (manifiesto).

Lee el manifiesto filtro.csv (filas kept=1), ejecuta HESS (restarts y
time_limit configurables) sobre cada archivo filt_*.cnf, y registra la
curva. Parada anticipada: si una instancia validada-SAT no se resuelve,
se detiene la prueba (criterio del usuario). CSV incremental con flush.

Uso:
  python curva_manifiesto.py --manifest filtro.csv --tlimit 900 \
      --restarts 2048 --ns 100 200 300 400 --out curva_man.csv
"""
from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

from hess_sat import SolverConfig, parse_dimacs, solve, verify_sat

HEADER = ("n", "alpha", "m", "seed", "archivo", "restarts", "status",
          "t_wall", "steps", "satisfied", "fp", "nota")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=str, default="filtro.csv")
    ap.add_argument("--ns", type=int, nargs="+", default=None,
                    help="filtrar por n (opcional)")
    ap.add_argument("--alpha", type=float, default=4.267)
    ap.add_argument("--tlimit", type=float, default=900.0)
    ap.add_argument("--restarts", type=int, default=2048)
    ap.add_argument("--out", type=str, default="curva_man.csv")
    args = ap.parse_args(argv)

    with open(args.manifest, encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["kept"] == "1"]
    if args.ns:
        rows = [r for r in rows if int(r["n"]) in args.ns]
    rows.sort(key=lambda r: int(r["n"]))

    out = Path(args.out)
    new_file = not out.exists()
    fh = open(out, "a", newline="", encoding="utf-8")
    writer = csv.writer(fh)
    if new_file:
        writer.writerow(HEADER)
        fh.flush()

    for r in rows:
        n = int(r["n"])
        seed = int(r["seed"])
        path = r["archivo"]
        if not Path(path).exists():
            print(f"# AVISO: falta {path}; se omite", flush=True)
            continue
        cnf = parse_dimacs(Path(path).read_text(encoding="utf-8"))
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
        writer.writerow((n, r["alpha"], cnf.m, seed, path, args.restarts,
                         result.status, round(elapsed, 3), result.steps,
                         result.best_satisfied, int(fp), nota))
        fh.flush()
        print(f"n={n:5d} m={cnf.m:5d} seed={seed} {path} | "
              f"{result.status:7s} t={elapsed:8.2f}s "
              f"pasos={result.steps:11d} "
              f"sat={result.best_satisfied}/{cnf.m} fp={int(fp)} {nota}",
              flush=True)

        if result.status != "SAT":
            print(f"# PARADA: n={n} (SAT validada por slime) no resolvio en "
                  f"{args.tlimit}s con restarts={args.restarts}.", flush=True)
            fh.close()
            return 0
    fh.close()
    print(f"# CSV: {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())