#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comparación cronometrada slime vs hess_sat en instancias duras cercanas al umbral.

Reglas (acordadas):
  * Límite de tiempo T por solver y por instancia (por defecto 10 s).
  * Si slime agota T (timeout del subprocess) o hess_sat agota T
    (UNKNOWN tras el portfolio), la instancia se EXCLUYE del conteo de
    tiempos y se reporta como excluida con su motivo.
  * La comparación de tiempos usa solo instancias resueltas por ambos
    dentro de T.

Salida: fila por instancia + resumen por densidad alpha + resumen global.

Uso:
  python compara_tiempos.py --n 100 --reps 8 --tlimit 10 --out cmp_tiempos.csv
"""
from __future__ import annotations

import argparse
import csv
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat


def run_slime(path: str, tlimit: float):
    """Devuelve (status, wall_time). status en {SAT, UNSAT, TIMEOUT, OTRO}."""
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            ["slime", path], capture_output=True, text=True, timeout=tlimit
        )
    except subprocess.TimeoutExpired:
        return "TIMEOUT", time.perf_counter() - started
    elapsed = time.perf_counter() - started
    if "s SATISFIABLE" in proc.stdout:
        return "SAT", elapsed
    if "s UNSATISFIABLE" in proc.stdout:
        return "UNSAT", elapsed
    return f"OTRO({proc.returncode})", elapsed


def run_hess(cnf, seed: int, tlimit: float):
    """Devuelve (status, wall_time, fp)."""
    started = time.perf_counter()
    result = portfolio_solve(cnf, PortfolioConfig(seed=seed, time_limit=tlimit))
    elapsed = time.perf_counter() - started
    fp = result.status == "SAT" and not verify_sat(cnf, result.assignment)
    return result.status, elapsed, fp


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--reps", type=int, default=8)
    ap.add_argument("--tlimit", type=float, default=10.0)
    ap.add_argument("--seed0", type=int, default=950000)
    ap.add_argument("--alphas", type=str, default="4.0,4.1,4.2,4.267,4.35,4.4")
    ap.add_argument("--out", type=str, default="cmp_tiempos.csv")
    args = ap.parse_args(argv)

    n = args.n
    T = args.tlimit
    alphas = [float(a) for a in args.alphas.split(",")]

    header = ("alpha", "m", "seed", "slime_status", "slime_t",
              "hess_status", "hess_t", "fp", "contada", "excluida_motivo")
    rows = []
    print(f"# n={n} reps={args.reps} T={T}s alphas={alphas}")
    print(f"# {'alpha':>6} {'m':>4} {'seed':>7} | {'slime':>8} {'t_slime':>8} | "
          f"{'hess':>8} {'t_hess':>8} | contada  motivo")

    for alpha in alphas:
        m = round(alpha * n)
        for rep in range(args.reps):
            seed = args.seed0 + 1000 * int(alpha * 100) + rep
            inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
            text = render_dimacs(inst)
            path = f"ct_{n}_{int(alpha*1000)}_{rep}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            cnf = parse_dimacs(text)

            slime_status, slime_t = run_slime(path, T)
            hess_status, hess_t, fp = run_hess(cnf, seed, T)

            motivo = ""
            contada = True
            if slime_status == "TIMEOUT":
                contada = False
                motivo = "slime_timeout"
            elif hess_status != "SAT":
                # hess agota el portfolio sin SAT: en UNSAT es esperable
                # (no tiene prueba de insatisfacibilidad); en SAT es timeout.
                contada = False
                motivo = "hess_timeout" if slime_status == "SAT" else "hess_no_unsat"
            if fp:
                contada = False
                motivo = (motivo + "+fp").strip("+")

            rows.append((alpha, m, seed, slime_status, round(slime_t, 4),
                         hess_status, round(hess_t, 4), int(fp),
                         int(contada), motivo))
            print(f"{alpha:6.3f} {m:4d} {seed:7d} | {slime_status:>8} "
                  f"{slime_t:8.3f} | {hess_status:>8} {hess_t:8.3f} | "
                  f"{'si' if contada else 'no ':<6}  {motivo}")

    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)

    # ---- resumen por alpha (solo filas contadas) ----
    by = defaultdict(list)
    for r in rows:
        by[float(r[0])].append(r)
    print("\n# resumen por alpha (solo instancias contadas)")
    print(f"# {'alpha':>6} {'contadas':>8} {'slime_med':>10} {'hess_med':>9} "
          f"{'hess_gana':>9} {'ratio_med':>10}")
    for a in sorted(by):
        g = [r for r in by[a] if r[8] == 1]
        if not g:
            print(f"{a:6.3f}        0/({len(by[a])})  -- sin instancias contadas")
            continue
        st = [r[4] for r in g]
        ht = [r[6] for r in g]
        wins = sum(1 for r in g if r[6] < r[4])
        ratios = [h / s for h, s in zip(ht, st) if s > 0]
        print(f"{a:6.3f}     {len(g):2d}/{len(by[a]):2d}  "
              f"{statistics.median(st):10.4f} {statistics.median(ht):9.4f} "
              f"{wins:4d}/{len(g):<4d} {statistics.median(ratios):10.3f}")

    # ---- resumen global ----
    g = [r for r in rows if r[8] == 1]
    excl = defaultdict(int)
    for r in rows:
        if r[8] == 0:
            excl[r[9]] += 1
    print(f"\n# global: {len(g)}/{len(rows)} instancias contadas")
    if g:
        st = [r[4] for r in g]
        ht = [r[6] for r in g]
        wins = sum(1 for r in g if r[6] < r[4])
        ratios = [h / s for h, s in zip(ht, st) if s > 0]
        print(f"# slime : mediana={statistics.median(st):.4f}s "
              f"media={statistics.mean(st):.4f}s max={max(st):.4f}s")
        print(f"# hess  : mediana={statistics.median(ht):.4f}s "
              f"media={statistics.mean(ht):.4f}s max={max(ht):.4f}s")
        print(f"# hess mas rapido en {wins}/{len(g)} instancias")
        if ratios:
            geo = statistics.geometric_mean(ratios)
            print(f"# ratio hess/slime: mediana={statistics.median(ratios):.3f} "
                  f"media={statistics.mean(ratios):.3f} geo={geo:.3f}")
    print(f"# exclusiones: {dict(excl) if excl else 'ninguna'}")
    print(f"# CSV: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())