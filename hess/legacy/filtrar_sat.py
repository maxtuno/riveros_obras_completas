#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Filtrado de instancias uniformes por SAT/UNSAT usando slime como oraculo.

Genera 3-CNF uniforme (sin plantar) en el umbral alpha, valida cada una con
slime (timeout configurable; UNKNOWN se descarta), y registra las SAT en un
manifeste para la prueba posterior de HESS.

CSV incremental con flush. Uso:
  python filtrar_sat.py --ns 100 200 --reps 6 --slime-timeout 60 --out filtro.csv
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import time
from pathlib import Path

from generador_cnf import generate_instance, render_dimacs

HEADER = ("n", "alpha", "m", "rep", "seed", "archivo", "slime_status",
          "slime_t", "kept")


def slime_status(path: str, tlimit: float):
    started = time.perf_counter()
    try:
        proc = subprocess.run(["slime", path], capture_output=True,
                              text=True, timeout=tlimit)
    except subprocess.TimeoutExpired:
        return "TIMEOUT", time.perf_counter() - started
    elapsed = time.perf_counter() - started
    if "s SATISFIABLE" in proc.stdout:
        return "SAT", elapsed
    if "s UNSATISFIABLE" in proc.stdout:
        return "UNSAT", elapsed
    return f"OTRO({proc.returncode})", elapsed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ns", type=int, nargs="+", required=True)
    ap.add_argument("--reps", type=int, default=6)
    ap.add_argument("--alpha", type=float, default=4.267)
    ap.add_argument("--slime-timeout", type=float, default=60.0)
    ap.add_argument("--keep", type=int, default=3,
                    help="maximo de SAT retenidas por n")
    ap.add_argument("--seed0", type=int, default=1020000)
    ap.add_argument("--out", type=str, default="filtro.csv")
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
        kept = 0
        for rep in range(args.reps):
            if kept >= args.keep:
                break
            seed = args.seed0 + n * 100 + rep
            inst = generate_instance(n=n, m=m, width_min=3, width_max=3,
                                     seed=seed)
            text = render_dimacs(inst)
            path = f"filt_{n}_{rep}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            status, elapsed = slime_status(path, args.slime_timeout)
            keep = int(status == "SAT" and kept < args.keep)
            writer.writerow((n, args.alpha, m, rep, seed, path, status,
                             round(elapsed, 3), keep))
            fh.flush()
            print(f"n={n:5d} rep={rep} seed={seed} slime={status:8s} "
                  f"t={elapsed:7.2f}s kept={keep}", flush=True)
            if keep:
                kept += 1
    fh.close()
    print(f"# CSV: {out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())