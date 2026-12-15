#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verifica que la optimizacion de CNFEvaluator no cambia la semantica.

Test de equivalencia bit a bit: para cada instancia y asignacion, la
secuencia de deltas de flip y el estado final (counts, unsat, unsat_set,
bits) de la version optimizada debe coincidir con la de la version original
(hess_sat_original.py). Si algo difiere, la calidad del solver podria
cambiar y el test falla.

Uso: python test_equivalence_cnf.py
"""
from __future__ import annotations

import random

from generador_cnf import generate_instance, render_dimacs
from hess_sat import CNFEvaluator as OptEvaluator
from hess_sat import parse_dimacs, random_start
import hess_sat_original as orig


def check_instance(cnf_text: str, seed: int) -> None:
    cnf = parse_dimacs(cnf_text)
    rng = random.Random(seed)
    for _ in range(5):
        start = random_start(cnf.n, rng)
        eo = OptEvaluator(cnf, start)
        er = orig.CNFEvaluator(cnf, start)
        # estado inicial identico
        assert eo.counts == er.counts, "counts iniciales difieren"
        assert eo.unsat == er.unsat, "unsat inicial difiere"
        assert eo.unsat_set == er.unsat_set, "unsat_set inicial difiere"
        # secuencia de flips identica
        for _ in range(300):
            var = rng.randrange(cnf.n)
            d_opt = eo.flip(var)
            d_orig = er.flip(var)
            assert d_opt == d_orig, f"delta difiere en var {var}"
        assert eo.bits == er.bits, "bits finales difieren"
        assert eo.counts == er.counts, "counts finales difieren"
        assert eo.unsat == er.unsat, "unsat final difiere"
        assert eo.unsat_set == er.unsat_set, "unsat_set final difiere"


def main() -> int:
    texts = []
    for n, m, seed in ((10, 40, 1), (30, 120, 2), (60, 255, 3), (100, 425, 4)):
        inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
        texts.append(render_dimacs(inst))
    texts.append(open("test.cnf", encoding="utf-8").read())
    for i, text in enumerate(texts):
        check_instance(text, seed=200 + i)
        print(f"[OK] instancia {i}: equivalencia bit a bit verificada")
    print("test_equivalence_cnf: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())