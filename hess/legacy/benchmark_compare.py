#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Benchmark original vs modificado: tiempo a SAT y caza de falsos positivos.

Diseno:
  - Instancias 3-CNF aleatorias (generador_cnf, semillas fijas) en el
    regimen cercano al umbral (alpha ~ 4.25) y en test.cnf.
  - Oracle: slime (estado SAT/UNSAT externo).
  - Para cada instancia y cada version (original, modificado):
      * portfolio_solve con limite de tiempo T;
      * si dice SAT: verificacion independiente del modelo (falsos
        positivos se reportan y cuentan);
      * si dice UNKNOWN con slime=UNSAT: se re-intenta con 4*T de tiempo
        (para comprobar que el UNKNOWN es por tiempo, no por bug).
  - Metrica: tiempo hasta SAT (mejor config), pasos, y conteos.

Uso: python benchmark_compare.py [reps] [alpha_x100] [tiempo_limite]
"""
from __future__ import annotations

import statistics
import subprocess
import sys
import time

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat
import hess_sat as mod
import hess_sat_original as orig


def slime_status(path: str) -> str:
    proc = subprocess.run(
        ["slime", path], capture_output=True, text=True, timeout=300
    )
    if "s SATISFIABLE" in proc.stdout:
        return "SAT"
    if "s UNSATISFIABLE" in proc.stdout:
        return "UNSAT"
    return f"OTRO({proc.returncode})"


def run_version(module, cnf, seed: str, tlimit: float):
    """Ejecuta el portfolio de una version; devuelve (status, sat, time, steps, fp)."""
    started = time.perf_counter()
    result = module.portfolio_solve(
        cnf, module.PortfolioConfig(seed=hash(seed) % 10000, time_limit=tlimit)
    )
    elapsed = time.perf_counter() - started
    fp = False
    if result.status == "SAT":
        fp = not module.verify_sat(cnf, result.assignment)
    return result.status, result.best_satisfied, elapsed, result.steps, fp


def main() -> int:
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    alpha = (int(sys.argv[2]) if len(sys.argv) > 2 else 425) / 100
    tlimit = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
    print(f"# reps={reps} alpha={alpha} time_limit={tlimit}s "
          f"(reintentos UNKNOWN con {4 * tlimit:.0f}s)")
    rows = []
    fp_total = {"original": 0, "modificado": 0}
    for rep in range(reps):
        seed = 50000 + rep
        m = int(alpha * 60) if rep % 2 == 0 else int(alpha * 100)
        n = 60 if rep % 2 == 0 else 100
        inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
        text = render_dimacs(inst)
        path = f"bench_{n}_{rep}.cnf"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        cnf = parse_dimacs(text)
        oracle = slime_status(path)
        line = {"n": n, "m": m, "seed": seed, "oracle": oracle}
        for name, module in (("original", orig), ("modificado", mod)):
            status, sat, elapsed, steps, fp = run_version(
                module, cnf, f"{seed}-{name}", tlimit)
            # reintentos si UNKNOWN y el oracle dice SAT (posible falso negativo)
            retries = 0
            while status == "UNKNOWN" and oracle == "SAT" and retries < 1:
                retries += 1
                status2, sat2, el2, st2, fp2 = run_version(
                    module, cnf, f"{seed}-{name}-r{retries}", 4 * tlimit)
                if status2 == "SAT" and not fp2:
                    status, sat, elapsed, steps = status2, sat2, el2, st2
                    break
            fp_total[name] += int(fp)
            line[name] = (status, sat, elapsed, steps, fp, retries)
        rows.append(line)
        o, md = line["original"], line["modificado"]
        print(f"n={n:3d} m={m:4d} seed={seed} slime={oracle:6s} | "
              f"orig: {o[0]:7s} {o[1]}/{m} t={o[2]:6.2f}s pasos={o[3]:7d} "
              f"fp={o[4]} r={o[5]} | "
              f"mod: {md[0]:7s} {md[1]}/{m} t={md[2]:6.2f}s pasos={md[3]:7d} "
              f"fp={md[4]} r={md[5]}")
    # resumen
    print("\n# resumen")
    for name in ("original", "modificado"):
        sat_times = [r[name][2] for r in rows if r[name][0] == "SAT"]
        unk_sat = sum(1 for r in rows if r["oracle"] == "SAT"
                      and r[name][0] != "SAT")
        fp = fp_total[name]
        if sat_times:
            print(f"{name:11s}: SAT {len(sat_times)}/{len(rows)} | "
                  f"tiempo mediano={statistics.median(sat_times):.2f}s "
                  f"media={statistics.mean(sat_times):.2f}s "
                  f"max={max(sat_times):.2f}s | "
                  f"falsos_negativos={unk_sat} | falsos_positivos={fp}")
        else:
            print(f"{name:11s}: sin SAT | falsos_negativos={unk_sat} "
                  f"| falsos_positivos={fp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())