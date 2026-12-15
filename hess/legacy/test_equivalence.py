#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verifica que la optimizacion de MaxLinState no cambia la semantica.

Test de equivalencia bit a bit: para cada instancia y cada asignacion de
partida, la secuencia de deltas de flip y el estado final (sat, unsat, bits)
de la version optimizada debe coincidir con la de la version original
(hess_sat_original.py). Si algo difiere, la calidad del solver podria
cambiar y el test falla.

Uso: python test_equivalence.py
"""
from __future__ import annotations

import random

from generador_cnf import generate_instance, render_dimacs
from hess_sat import MaxLinInstance as OptInstance
from hess_sat import MaxLinState as OptState
from hess_sat import parse_dimacs, random_start
import hess_sat_original as orig


def check_instance(cnf_text: str, seed: int) -> None:
    cnf = parse_dimacs(cnf_text)
    lin_opt = OptInstance.from_cnf(cnf)
    lin_orig = orig.MaxLinInstance.from_cnf(cnf)
    rng = random.Random(seed)
    for _ in range(5):
        start = random_start(cnf.n, rng)
        so = OptState(lin_opt, start)
        sr = orig.MaxLinState(lin_orig, start)
        # estado inicial identico
        assert so.sat == sr.sat, "sat inicial difiere"
        assert so.unsat == sr.unsat, "unsat inicial difiere"
        # secuencia de flips identica
        for _ in range(200):
            var = rng.randrange(cnf.n)
            d_opt = so.flip(var)
            d_orig = sr.flip(var)
            assert d_opt == d_orig, f"delta difiere en var {var}"
        assert so.bits == sr.bits, "bits finales difieren"
        assert so.unsat == sr.unsat, "unsat final difiere"


def main() -> int:
    # varias instancias: pequenas, medianas, test.cnf
    texts = []
    for n, m, seed in ((10, 40, 1), (30, 120, 2), (60, 255, 3), (100, 425, 4)):
        inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
        texts.append(render_dimacs(inst))
    texts.append(open("test.cnf", encoding="utf-8").read())
    for i, text in enumerate(texts):
        check_instance(text, seed=100 + i)
        print(f"[OK] instancia {i}: equivalencia bit a bit verificada")
    print("test_equivalence: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())