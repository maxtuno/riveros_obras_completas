#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Curva de crecimiento implicito de HESS: tiempo/pasos vs n.

Variantes de instancia (--kind):
  * uniform: 3-CNF uniforme (clausulas aleatorias sin modelo).
  * planted: 3-CNF con modelo plantado (SAT por construccion).
  * xorsat:  3-CNF mas una instancia XOR-SAT plantada (k-XOR) con
             clausulas de 3 literales (a^b^c) via 4 clausulas por XOR.
             El regimen es dificil para busqueda local y las estructuras
             lineales son el talon de Aquiles de los CDCL.

Metricas: wall-clock hasta SAT, pasos del portfolio, censuras (UNKNOWN).
CSV incremental (append + flush).

Uso:
  python crecimiento2.py --kind xorsat --ns 50 100 --reps 2 --tlimit 60 --out crec2.csv
"""
from __future__ import annotations

import argparse
import csv
import random
import sys
import time
from pathlib import Path

from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat

HEADER = ("kind", "n", "m", "rep", "seed", "status", "t_wall", "steps",
          "satisfied", "fp")


def gen_xorsat(n: int, k: int, seed: int) -> str:
    """Instancia: k XOR-3 plantadas + relleno uniforme al umbral 4.267.

    Cada XOR a^b^c=p se codifica con UNA clausula de 3 literales:
      p=1: (a b c), (a -b -c), (-a b -c), (-a -b c)  [paridad impar]
      p=0: (-a -b -c), (a b -c), (a -b c), (-a b c)  [paridad par]
    El modelo plantado satisface todas las clausulas elegidas.
    """
    rng = random.Random(seed)
    m_target = round(4.267 * n)
    m_xor = k
    m_fill = max(0, m_target - m_xor)
    model = [rng.getrandbits(1) for _ in range(n)]
    clauses: list[str] = []
    odd_forms = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]
    even_forms = [(-1, -1, -1), (1, 1, -1), (1, -1, 1), (-1, 1, 1)]
    for _ in range(k):
        vars_ = rng.sample(range(1, n + 1), 3)
        par = model[vars_[0] - 1] ^ model[vars_[1] - 1] ^ model[vars_[2] - 1]
        forms = odd_forms if par == 1 else even_forms
        signs = rng.choice(forms)
        lits = [s * v for s, v in zip(signs, vars_)]
        clauses.append(" ".join(map(str, lits)) + " 0")
    seen: set[tuple[int, ...]] = set()
    while len(clauses) < m_target:
        vars_ = rng.sample(range(1, n + 1), 3)
        key = tuple(sorted(vars_))
        if key in seen:
            continue
        seen.add(key)
        lits = [v if rng.getrandbits(1) else -v for v in vars_]
        clauses.append(" ".join(map(str, lits)) + " 0")
    header = f"p cnf {n} {len(clauses)}\n"
    return header + "\n".join(clauses) + "\n"


def gen_uniform_planted(n: int, alpha: float, seed: int, planted: bool) -> str:
    from generador_cnf import generate_instance, render_dimacs
    m = round(alpha * n)
    inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed,
                             planted=planted)
    return render_dimacs(inst)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kind", choices=["uniform", "planted", "xorsat"],
                    default="xorsat")
    ap.add_argument("--ns", type=int, nargs="+", required=True)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--alpha", type=float, default=4.267)
    ap.add_argument("--kxor", type=int, default=0,
                    help="numero de XOR-3 plantadas (kind=xorsat)")
    ap.add_argument("--tlimit", type=float, default=60.0)
    ap.add_argument("--seed0", type=int, default=990000)
    ap.add_argument("--out", type=str, default="crecimiento2.csv")
    args = ap.parse_args(argv)

    out = Path(args.out)
    new_file = not out.exists()
    fh = open(out, "a", newline="", encoding="utf-8")
    writer = csv.writer(fh)
    if new_file:
        writer.writerow(HEADER)
        fh.flush()

    for n in args.ns:
        for rep in range(args.reps):
            seed = args.seed0 + n * 10 + rep
            if args.kind == "xorsat":
                k = args.kxor if args.kxor > 0 else max(1, n // 50)
                text = gen_xorsat(n, k, seed)
            elif args.kind == "planted":
                text = gen_uniform_planted(n, args.alpha, seed, True)
            else:
                text = gen_uniform_planted(n, args.alpha, seed, False)
            path = f"c2_{args.kind}_{n}_{rep}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            cnf = parse_dimacs(text)

            started = time.perf_counter()
            result = portfolio_solve(
                cnf, PortfolioConfig(seed=seed, time_limit=args.tlimit)
            )
            elapsed = time.perf_counter() - started
            fp = result.status == "SAT" and not verify_sat(cnf, result.assignment)
            writer.writerow((args.kind, n, cnf.m, rep, seed, result.status,
                             round(elapsed, 3), result.steps,
                             result.best_satisfied, int(fp)))
            fh.flush()
            print(f"{args.kind:8s} n={n:5d} m={cnf.m:5d} rep={rep} seed={seed} | "
                  f"{result.status:7s} t={elapsed:7.2f}s pasos={result.steps:9d} "
                  f"sat={result.best_satisfied}/{cnf.m} fp={int(fp)}")
    fh.close()
    print(f"# CSV: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())