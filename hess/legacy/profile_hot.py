#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Perfilado del solver para localizar cuellos de botella.

Mide, sobre varias instancias, el tiempo acumulado en cada funcion caliente
usando cProfile, y ademas un micro-benchmark de las operaciones internas
(construccion de instancia, flip, polish, walksat).

Uso: python profile_hot.py
"""
from __future__ import annotations

import cProfile
import pstats
import io
import random
import time

from generador_cnf import generate_instance, render_dimacs
from hess_sat import (
    CNFEvaluator,
    MaxLinInstance,
    MaxLinState,
    PortfolioConfig,
    SolverConfig,
    parse_dimacs,
    portfolio_solve,
    polish_cnf,
    polish_maxlin,
    random_start,
    walksat,
)


def microbench() -> None:
    rng = random.Random(0)
    print("# micro-benchmark (n=100, m=425)")
    inst = generate_instance(n=100, m=425, width_min=3, width_max=3, seed=1)
    cnf = parse_dimacs(render_dimacs(inst))
    lin = MaxLinInstance.from_cnf(cnf)
    start = random_start(cnf.n, rng)

    # construccion de instancia
    t = time.perf_counter()
    for _ in range(50):
        MaxLinInstance.from_cnf(cnf)
    print(f"  from_cnf            : {(time.perf_counter()-t)/50*1000:8.3f} ms")

    # estado inicial
    t = time.perf_counter()
    for _ in range(200):
        MaxLinState(lin, start)
    print(f"  MaxLinState init    : {(time.perf_counter()-t)/200*1000:8.3f} ms")

    # flips
    state = MaxLinState(lin, start)
    t = time.perf_counter()
    for _ in range(20000):
        v = rng.randrange(cnf.n)
        state.flip(v)
        state.flip(v)
    print(f"  flip (par)          : {(time.perf_counter()-t)/20000*1000:8.3f} ms")

    # polish maxlin
    t = time.perf_counter()
    for _ in range(20):
        polish_maxlin(lin, start)
    print(f"  polish_maxlin       : {(time.perf_counter()-t)/20*1000:8.3f} ms")

    # evaluator + walksat
    t = time.perf_counter()
    for _ in range(20):
        walksat(cnf, start, rng, 2000)
    print(f"  walksat(2000)       : {(time.perf_counter()-t)/20*1000:8.3f} ms")

    # polish cnf
    t = time.perf_counter()
    for _ in range(20):
        polish_cnf(cnf, start)
    print(f"  polish_cnf          : {(time.perf_counter()-t)/20*1000:8.3f} ms")


def profile_solve() -> None:
    print("\n# cProfile de portfolio_solve en test.cnf (n=250, m=1000)")
    text = open("test.cnf", encoding="utf-8").read()
    cnf = parse_dimacs(text)
    pr = cProfile.Profile()
    pr.enable()
    portfolio_solve(cnf, PortfolioConfig(seed=1, time_limit=20.0))
    pr.disable()
    s = io.StringIO()
    ps = pstats.Stats(pr, stream=s).sort_stats("cumulative")
    ps.print_stats(18)
    print(s.getvalue())


if __name__ == "__main__":
    microbench()
    profile_solve()