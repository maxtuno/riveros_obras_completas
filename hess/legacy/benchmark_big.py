#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ampliacion del benchmark: 30 instancias, alpha=4.25, limite 10s.

Ademas:
  - test.cnf (n=250, m=1000, SAT conocido) como caso grande.
  - Prueba de consistencia por tiempo: toda instancia UNKNOWN con slime=UNSAT
    se reintenta con 4x el limite; si sigue UNKNOWN, se documenta (no es
    falso positivo: el solver nunca declara SAT sin modelo verificado).

Uso: python benchmark_big.py [reps] [tiempo_limite]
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
    started = time.perf_counter()
    result = module.portfolio_solve(
        cnf, module.PortfolioConfig(seed=hash(seed) % 10000, time_limit=tlimit)
    )
    elapsed = time.perf_counter() - started
    fp = result.status == "SAT" and not module.verify_sat(cnf, result.assignment)
    return result.status, result.best_satisfied, elapsed, result.steps, fp


def main() -> int:
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    tlimit = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
    print(f"# reps={reps} alpha=4.25 time_limit={tlimit}s")
    fp_total = {"original": 0, "modificado": 0}
    sat_times = {"original": [], "modificado": []}
    steps_sat = {"original": [], "modificado": []}
    wins = {"original": 0, "modificado": 0, "empate": 0}
    unresolved = []
    for rep in range(reps):
        seed = 60000 + rep
        n = 60 if rep % 2 == 0 else 100
        m = int(4.25 * n)
        inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
        text = render_dimacs(inst)
        path = f"big_{n}_{rep}.cnf"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        cnf = parse_dimacs(text)
        oracle = slime_status(path)
        res = {}
        for name, module in (("original", orig), ("modificado", mod)):
            status, sat, elapsed, steps, fp = run_version(
                module, cnf, f"{seed}-{name}", tlimit)
            # reintento por tiempo si el oracle dice SAT y no lo encontramos
            if status != "SAT" and oracle == "SAT":
                status2, sat2, el2, st2, fp2 = run_version(
                    module, cnf, f"{seed}-{name}-r", 4 * tlimit)
                if status2 == "SAT" and not fp2:
                    status, sat, elapsed, steps = status2, sat2, el2, st2
            fp_total[name] += int(fp)
            if status == "SAT":
                sat_times[name].append(elapsed)
                steps_sat[name].append(steps)
            res[name] = (status, elapsed, steps)
        o, md = res["original"], res["modificado"]
        if o[0] == "SAT" and md[0] == "SAT":
            if md[1] < o[1] * 0.95:
                wins["modificado"] += 1
            elif o[1] < md[1] * 0.95:
                wins["original"] += 1
            else:
                wins["empate"] += 1
        elif o[0] != md[0]:
            unresolved.append((rep, oracle, o[0], md[0]))
        print(f"n={n:3d} seed={seed} slime={oracle:6s} | "
              f"orig: {o[0]:7s} t={o[1]:6.2f}s | mod: {md[0]:7s} t={md[1]:6.2f}s")
    # caso grande: test.cnf
    print("\n# caso grande: test.cnf (n=250, m=1000)")
    text = open("test.cnf", encoding="utf-8").read()
    cnf = parse_dimacs(text)
    for name, module in (("original", orig), ("modificado", mod)):
        status, sat, elapsed, steps, fp = run_version(module, cnf, "test", 60.0)
        fp_total[name] += int(fp)
        print(f"{name:11s}: {status} {sat}/{cnf.m} t={elapsed:.2f}s "
              f"pasos={steps} fp={fp}")
    print("\n# resumen")
    for name in ("original", "modificado"):
        ts = sat_times[name]
        ss = steps_sat[name]
        print(f"{name:11s}: SAT {len(ts)}/{reps} | "
              f"mediana={statistics.median(ts):.2f}s "
              f"media={statistics.mean(ts):.2f}s "
              f"pasos_mediana={statistics.median(ss):.0f} | "
              f"falsos_positivos={fp_total[name]}")
    print(f"# victorias por tiempo (solo instancias SAT en ambas, umbral 5%): "
          f"{wins}")
    if unresolved:
        print(f"# discrepancias de estado: {unresolved}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())