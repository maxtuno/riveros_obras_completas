#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Experimento de tasa de exito SAT: HESS+reparacion vs slime.

Instancias 3-CNF aleatorias (generador_cnf, semilla fija) en el regimen
cercano al umbral de satisfacibilidad (alpha ~ 4.2-4.3). Para cada instancia:
  - estado con slime (oracle externo);
  - resolucion con hess_sat (portfolio, limite de tiempo);
  - si hess_sat dice SAT, verificacion independiente del modelo.

Uso: python experiment_sat.py [n] [repeticiones] [tiempo_limite]
"""
from __future__ import annotations

import subprocess
import sys
import time

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat


def slime_status(path: str) -> str:
    proc = subprocess.run(
        ["slime", path], capture_output=True, text=True, timeout=120
    )
    out = proc.stdout
    if "s SATISFIABLE" in out:
        return "SAT"
    if "s UNSATISFIABLE" in out:
        return "UNSAT"
    return f"OTRO({proc.returncode})"


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    tlimit = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
    print(f"# n={n} reps={reps} time_limit={tlimit}s "
          f"(alpha objetivo ~ 4.25)")
    agree = 0
    sat_found = 0
    sat_verified = 0
    unsat_confirmed = 0
    for rep in range(reps):
        seed = 50000 + rep
        inst = generate_instance(n=n, m=int(4.25 * n), width_min=3,
                                 width_max=3, seed=seed)
        text = render_dimacs(inst)
        path = f"exp_{n}_{rep}.cnf"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        cnf = parse_dimacs(text)
        oracle = slime_status(path)
        started = time.perf_counter()
        result = portfolio_solve(cnf, PortfolioConfig(seed=seed,
                                                      time_limit=tlimit))
        elapsed = time.perf_counter() - started
        verified = (result.status == "SAT"
                    and verify_sat(cnf, result.assignment))
        if verified:
            sat_verified += 1
        if result.status == "SAT":
            sat_found += 1
        # acuerdo: SAT<=>SAT exacto; UNSAT de slime con UNKNOWN de hess_sat
        # se cuenta como "sin contradiccion" (hess_sat no prueba UNSAT)
        match = (oracle == "SAT" and result.status == "SAT") or \
                (oracle == "UNSAT" and result.status in ("UNSAT", "UNKNOWN"))
        agree += int(match)
        if oracle == "UNSAT" and result.status == "UNKNOWN":
            unsat_confirmed += 1
        print(f"rep={rep} seed={seed} slime={oracle:6s} "
              f"hess_sat={result.status:7s} "
              f"satisfechas={result.satisfied}/{result.m} "
              f"verificado={verified} t={elapsed:.2f}s")
    print(f"# sin contradiccion: {agree}/{reps}; "
          f"SAT encontrados: {sat_found} (verificados: {sat_verified}); "
          f"UNSAT de slime sin contradecir: {unsat_confirmed}/{reps}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())