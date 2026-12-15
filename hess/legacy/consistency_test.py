#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test de consistencia por tiempo (anti falso-positivo / falso-negativo).

Protocolo:
  - Instancias SAT (oracle slime) que el original NO resolvio en 10s:
    se re-intentan con 40s y 120s. Si aparecen, el UNKNOWN anterior era
    por tiempo (consistente).
  - Instancias UNSAT (oracle slime): ninguna version debe declarar SAT
    jamas (verificacion de modelo obligatoria). Se documenta el mejor
    conteo alcanzado.
  - Regla de honestidad: un SAT solo se reporta si verify_sat pasa.

Uso: python consistency_test.py
"""
from __future__ import annotations

import subprocess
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


def attempt(module, cnf, seed: str, tlimit: float):
    started = time.perf_counter()
    result = module.portfolio_solve(
        cnf, module.PortfolioConfig(seed=hash(seed) % 10000, time_limit=tlimit)
    )
    elapsed = time.perf_counter() - started
    fp = result.status == "SAT" and not module.verify_sat(cnf, result.assignment)
    return result.status, result.best_satisfied, elapsed, fp


def main() -> int:
    print("# parte 1: SAT no resueltos con 10s -> reintentos 40s/120s")
    # seed 60000: original UNKNOWN con 10s en benchmark_big
    for seed, n in ((60000, 60),):
        inst = generate_instance(n=n, m=int(4.25 * n), width_min=3,
                                 width_max=3, seed=seed)
        cnf = parse_dimacs(render_dimacs(inst))
        for name, module in (("original", orig), ("modificado", mod)):
            for tlimit in (40.0, 120.0):
                status, sat, elapsed, fp = attempt(
                    module, cnf, f"{seed}-{name}-{int(tlimit)}", tlimit)
                print(f"seed={seed} {name:11s} T={tlimit:5.0f}s -> {status} "
                      f"{sat}/{cnf.m} t={elapsed:.2f}s fp={fp}")
    print("\n# parte 2: UNSAT jamas deben dar SAT (oracle slime)")
    unsat_seeds = [(60001, 100), (60002, 60), (60003, 100)]
    for seed, n in unsat_seeds:
        inst = generate_instance(n=n, m=int(4.25 * n), width_min=3,
                                 width_max=3, seed=seed)
        text = render_dimacs(inst)
        path = f"cons_{n}_{seed}.cnf"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        oracle = slime_status(path)
        cnf = parse_dimacs(text)
        for name, module in (("original", orig), ("modificado", mod)):
            status, sat, elapsed, fp = attempt(module, cnf, f"{seed}-{name}",
                                               30.0)
            flag = "!!FALSO-POSITIVO!!" if status == "SAT" else "ok"
            print(f"seed={seed} slime={oracle} {name:11s} -> {status} "
                  f"{sat}/{cnf.m} t={elapsed:.2f}s {flag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())