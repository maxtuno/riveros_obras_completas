#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Estudio del radio de dificultad de hess_sat vs el oráculo externo slime.

Definición operacional de "radio de dificultad": para cada densidad
alpha = m/n de una 3-CNF aleatoria uniforme, la distancia al umbral de
fase alpha_c ~ 4.267. Se mide el desempeño de hess_sat (portfolio, con
límite de tiempo T) en función de |alpha - alpha_c|:

  * tasa de SAT dentro del límite T;
  * tiempo mediano a SAT;
  * falsos negativos (hess_sat UNKNOWN mientras slime dice SAT), con un
    reintento de 4*T cuando ocurre;
  * falsos positivos (hess_sat dice SAT y verify_sat falla);
  * tasa de SAT de slime como oráculo (control de la instancia).

Salida: una fila por instancia y un resumen por densidad alpha.

Uso:
  python radio_dificultad.py --n 60 --reps 5 --tlimit 10
  python radio_dificultad.py --n 60 --reps 5 --tlimit 10 --out rd_resultados.csv
"""
from __future__ import annotations

import argparse
import csv
import statistics
import subprocess
import sys
import time
from pathlib import Path

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat

ALPHA_C = 4.267  # umbral de fase empírico para 3-SAT aleatorio


def slime_status(path: str, timeout: float = 300.0) -> str:
    proc = subprocess.run(
        ["slime", path], capture_output=True, text=True, timeout=timeout
    )
    if "s SATISFIABLE" in proc.stdout:
        return "SAT"
    if "s UNSATISFIABLE" in proc.stdout:
        return "UNSAT"
    return f"OTRO({proc.returncode})"


def run_hess(cnf, seed: int, tlimit: float):
    """Ejecuta portfolio_solve; devuelve (status, satisfied, elapsed, steps, fp)."""
    started = time.perf_counter()
    result = portfolio_solve(
        cnf, PortfolioConfig(seed=seed, time_limit=tlimit)
    )
    elapsed = time.perf_counter() - started
    fp = result.status == "SAT" and not verify_sat(cnf, result.assignment)
    return result.status, result.best_satisfied, elapsed, result.steps, fp


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, default=60, help="número de variables")
    ap.add_argument("--reps", type=int, default=5, help="instancias por alpha")
    ap.add_argument("--tlimit", type=float, default=10.0, help="límite de tiempo (s)")
    ap.add_argument("--seed0", type=int, default=900000, help="semilla base")
    ap.add_argument("--out", type=str, default=None, help="CSV de resultados")
    args = ap.parse_args(argv)

    n = args.n
    m_crit = round(ALPHA_C * n)
    # densidades alrededor del umbral: desde muy sub-crítico hasta supra-crítico
    alphas = [round(a, 3) for a in (
        1.0, 2.0, 3.0, 3.5, 3.8, 4.0, 4.1, 4.2, 4.267, 4.35, 4.5, 5.0, 6.0
    )]

    rows = []
    print(f"# n={n} reps={args.reps} tlimit={args.tlimit}s "
          f"m_crit={m_crit} alpha_c={ALPHA_C}")
    header = ("alpha", "m", "dist", "seed", "slime", "status", "sat",
              "steps", "fp", "retried", "t_final")
    print("# " + " | ".join(header))

    for alpha in alphas:
        m = round(alpha * n)
        dist = alpha - ALPHA_C
        sat_times = []
        hess_sat_count = 0
        false_neg = 0
        false_pos = 0
        slime_sat_count = 0
        for rep in range(args.reps):
            seed = args.seed0 + 1000 * int(alpha * 100) + rep
            inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
            text = render_dimacs(inst)
            path = f"rd_{n}_{int(alpha*1000)}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            cnf = parse_dimacs(text)
            oracle = slime_status(path)
            if oracle == "SAT":
                slime_sat_count += 1
            status, sat, elapsed, steps, fp = run_hess(cnf, seed, args.tlimit)
            retried = 0
            t_final = elapsed
            if status == "UNKNOWN" and oracle == "SAT":
                # reintento con 4*T para distinguir UNKNOWN por tiempo de bug
                retried = 1
                status, sat, elapsed2, steps2, fp2 = run_hess(
                    cnf, seed + 7777, 4 * args.tlimit)
                t_final = elapsed + elapsed2
                if status == "SAT":
                    fp = fp or fp2
            if status == "SAT":
                hess_sat_count += 1
                sat_times.append(t_final)
            if status == "UNKNOWN" and oracle == "SAT":
                false_neg += 1
            false_pos += int(fp)
            rows.append((alpha, m, round(dist, 3), seed, oracle, status, sat,
                         steps, int(fp), retried, round(t_final, 3)))
            print(f"{alpha:6.3f} | {m:4d} | {dist:+6.3f} | {seed} | "
                  f"{oracle:6s} | {status:7s} | {sat:4d} | {t_final:7.3f} | "
                  f"{steps:8d} | {int(fp)} | {retried}")

        print(f"# alpha={alpha:6.3f} m={m:4d} dist={dist:+6.3f}: "
              f"hess SAT {hess_sat_count}/{args.reps} "
              f"(slime SAT {slime_sat_count}/{args.reps}) "
              f"mediana_t={statistics.median(sat_times) if sat_times else float('nan'):.3f}s "
              f"FN={false_neg} FP={false_pos}")

    if args.out:
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
        print(f"# CSV escrito en {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())