#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test de significancia: sign test sobre tiempos a SAT (original vs mod).

Reutiliza las instancias SAT de benchmark_big (semillas 60000-60029) y
computa, para cada instancia resuelta por ambas versiones, la diferencia
de tiempo. Reporta mediana de diferencia y p-valor del sign test binomial
(bilateral), asumiendo independencia entre instancias.

Uso: python sign_test.py
"""
from __future__ import annotations

import math
import statistics
import time

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat
import hess_sat as mod
import hess_sat_original as orig

SEEDS = [60000, 60004, 60005, 60006, 60007, 60009, 60013, 60016, 60017,
         60019, 60020, 60021, 60022, 60023, 60025, 60027, 60029]


def run(module, cnf, seed: str, tlimit: float = 30.0):
    """Intenta hasta 3 semillas de portfolio hasta 30s; devuelve el mejor SAT."""
    best = ("UNKNOWN", math.inf, None)
    for attempt in range(3):
        started = time.perf_counter()
        result = module.portfolio_solve(
            cnf, module.PortfolioConfig(
                seed=(hash(seed) + attempt) % 10000, time_limit=tlimit)
        )
        elapsed = time.perf_counter() - started
        if result.status == "SAT":
            assert module.verify_sat(cnf, result.assignment)
            if elapsed < best[1]:
                best = ("SAT", elapsed, result)
            break
        if elapsed > best[1]:
            best = (result.status, elapsed, result)
    return best[0], best[1]


def sign_test_pvalue(wins: int, n: int) -> float:
    """p-valor bilateral del sign test binomial(0.5)."""
    k = min(wins, n - wins)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def main() -> int:
    diffs = []
    for seed in SEEDS:
        n = 60 if seed % 2 == 0 else 100
        inst = generate_instance(n=n, m=int(4.25 * n), width_min=3,
                                 width_max=3, seed=seed)
        cnf = parse_dimacs(render_dimacs(inst))
        s1, t1 = run(orig, cnf, f"{seed}-o")
        s2, t2 = run(mod, cnf, f"{seed}-m")
        assert s1 == "SAT" and s2 == "SAT", (seed, s1, s2)
        diffs.append((seed, t1, t2, t2 - t1))
        print(f"seed={seed} orig={t1:6.2f}s mod={t2:6.2f}s "
              f"diff={t2 - t1:+6.2f}s")
    wins = sum(1 for d in diffs if d[3] < 0)
    n = len(diffs)
    med = statistics.median(d[3] for d in diffs)
    p = sign_test_pvalue(wins, n)
    print(f"\n# n={n} victorias del modificado={wins} "
          f"mediana(diff mod-orig)={med:+.2f}s p(bilateral)={p:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())