#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificacion por fuerza bruta de la transformacion de Fourier de hess_sat.py.

Afirmaciones verificadas (exhaustivas, no aleatorias):
  (A) Para toda asignacion x en {0,1}^n:
        score_lineal(x) == 4 * (clausulas satisfechas de la CNF)
      donde score_lineal usa las ecuaciones de MaxLinInstance.from_cnf
      con pesos unitarios y bits fijos (0,1) en las variables n, n+1.
  (B) total_weight == 4m  y  baseline == total_weight - 4m
      (es decir, el umbral B = W - 2^(K-1) m del docstring con K=3).
  (C) El maximo lineal es 4m si y solo si la CNF es satisfacible
      (chequeado por barrido exhaustivo en instancias pequenas).

Uso: python verify_fourier.py
"""
from __future__ import annotations

import itertools
import random

from hess_sat import CNF, MaxLinInstance, parse_dimacs


def check_instance(cnf: CNF, label: str, clause_weights=None) -> None:
    inst = MaxLinInstance.from_cnf(cnf, clause_weights)
    m = cnf.m
    cw = list(clause_weights) if clause_weights is not None else [1] * len(
        cnf.constraints)
    # (B) identidades de peso:
    #   W = suma_c (2^{w_c} - 1) * 2^{3-w_c} * cw_c   (todos los subconjuntos
    #       no vacios como ecuaciones, con escala de Fourier 2^{3-w})
    #   baseline = W - 4 * suma(cw)   (umbral B = W - 2^{K-1} m con K=3)
    w_expected = sum(
        ((1 << c.width) - 1) * (1 << (3 - c.width)) * wt
        for c, wt in zip(cnf.constraints, cw)
    )
    assert inst.total_weight == w_expected, (
        label, inst.total_weight, w_expected)
    assert inst.baseline == inst.total_weight - 4 * sum(cw), (
        label, inst.baseline, inst.total_weight - 4 * sum(cw))
    # (A) exactitud punto a punto
    for bits in itertools.product((0, 1), repeat=cnf.n):
        score = inst.score(bits)
        sat = cnf.satisfied_count(bits)
        assert score == 4 * sat, (label, bits, score, sat)
    print(f"[OK] {label}: n={cnf.n} m={m} W={inst.total_weight} "
          f"B={inst.baseline}; {2**cnf.n} asignaciones verificadas")


def check_maxiff(cnf: CNF, label: str) -> None:
    """(C) max lineal == 4m  <=>  CNF satisfacible (exhaustivo)."""
    inst = MaxLinInstance.from_cnf(cnf)
    best = max(inst.score(bits) for bits in itertools.product((0, 1), repeat=cnf.n))
    sat_exists = any(cnf.satisfied_count(bits) == cnf.m
                     for bits in itertools.product((0, 1), repeat=cnf.n))
    assert (best == 4 * cnf.m) == sat_exists, (label, best, sat_exists)
    print(f"[OK] {label}: max lineal={best} (4m={4*cnf.m}), "
          f"sat={sat_exists}; equivalencia verificada")


def main() -> int:
    # Instancia SAT pequena
    sat = parse_dimacs("p cnf 3 3\n1 0\n-1 2 0\n2 3 0\n")
    check_instance(sat, "sat-3var")
    check_maxiff(sat, "sat-3var")

    # Instancia UNSAT pequena (todas las combinaciones de signos)
    unsat = parse_dimacs(
        "p cnf 3 8\n"
        "1 2 3 0\n1 2 -3 0\n1 -2 3 0\n1 -2 -3 0\n"
        "-1 2 3 0\n-1 2 -3 0\n-1 -2 3 0\n-1 -2 -3 0\n")
    check_instance(unsat, "unsat-3var")
    check_maxiff(unsat, "unsat-3var")

    # Anchos mixtos (1, 2 y 3 literales) con pesos unitarios
    mixed = parse_dimacs(
        "p cnf 4 6\n1 0\n-1 2 0\n3 -4 0\n-2 -3 4 0\n1 -4 0\n-1 -2 -3 0\n")
    check_instance(mixed, "anchos-mixtos")
    check_maxiff(mixed, "anchos-mixtos")

    # Pesos por clausula: la identidad pasa a score == 4 * suma(pesos satisfechos)
    mixed_w = [1, 2, 3, 1, 2, 3]
    inst = MaxLinInstance.from_cnf(mixed, clause_weights=mixed_w)
    for bits in itertools.product((0, 1), repeat=mixed.n):
        score = inst.score(bits)
        w = sum(wt for wt, c in zip(mixed_w, mixed.constraints)
                if c.satisfied(bits))
        assert score == 4 * w, (bits, score, w)
    print("[OK] anchos-mixtos ponderada: score == 4 * suma(pesos satisfechos)")

    # Instancia aleatoria mediana (n=14, m=40): barrido exhaustivo 2^14
    rng = random.Random(42)
    clauses = []
    seen = set()
    while len(clauses) < 40:
        vars_ = rng.sample(range(1, 15), 3)
        lits = tuple(v if rng.getrandbits(1) else -v for v in vars_)
        key = tuple(sorted(lits, key=lambda l: (abs(l), l)))
        if key in seen:
            continue
        seen.add(key)
        clauses.append(" ".join(map(str, lits)) + " 0")
    rand_cnf = parse_dimacs("p cnf 14 40\n" + "\n".join(clauses) + "\n")
    check_instance(rand_cnf, "aleatoria-14x40")
    check_maxiff(rand_cnf, "aleatoria-14x40")

    print("verify_fourier: todas las verificaciones OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())