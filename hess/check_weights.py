#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificacion del umbral con pesos por clausula.

Tesis: con pesos enteros gamma_C > 0 y 3-CNF de ancho 3,
    W(gamma) = 7 * sum_C gamma_C,      B(gamma) = W - 4 * sum_C gamma_C
    U(x) = B(gamma) + 4 * sum_{C insatisfecha por x} gamma_C
y por tanto U(x) = B(gamma) si y solo si x satisface toda la CNF.

Se comprueba por enumeracion exhaustiva de {0,1}^n para n pequeno con pesos
aleatorios, y tambien para anchos mixtos (w <= 3).

Uso: python check_weights.py
"""
from __future__ import annotations

import importlib.util
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("hess_py", ROOT / "hess_sat.py")
hess_py = importlib.util.module_from_spec(spec)
sys.modules["hess_py"] = hess_py
spec.loader.exec_module(hess_py)


def build_text(clauses, n):
    lines = [f"p cnf {n} {len(clauses)}"]
    for c in clauses:
        lines.append(" ".join(str(x) for x in c) + " 0")
    return "\n".join(lines) + "\n"


def main() -> int:
    ok = True
    for trial in range(40):
        rng = random.Random(1000 + trial)
        n = rng.randint(4, 7)
        m = rng.randint(3, 12)
        clauses = []
        for _ in range(m):
            w = 3 if trial % 3 == 0 else rng.randint(1, 3)
            vs = rng.sample(range(1, n + 1), w)
            clauses.append([v if rng.getrandbits(1) else -v for v in vs])
        inst = hess_py.parse_dimacs(build_text(clauses, n))
        gamma = [rng.randint(1, 8) for _ in range(inst.m)]
        work = hess_py.Instance(**{**inst.__dict__})
        work.eq_w = inst.eq_w[:]
        work.occ_w = inst.occ_w[:]
        hess_py.apply_clause_weights(work, gamma)
        # W y B teoricos
        W_th = sum(g * ((1 << (3 - len(c))) - 1 << (3 - len(c)) if False else
                        ((1 << len(c)) - 1) * (1 << (3 - len(c)))) for g, c in
                   zip(gamma, inst.cl))
        Sg = sum(gamma)
        B_th = W_th - 4 * Sg
        if work.W != W_th or work.B != B_th:
            print(f"FALLO W/B en trial {trial}: {work.W}/{W_th} {work.B}/{B_th}")
            ok = False
            break
        # enumeracion exhaustiva
        for bits in itertools.product((0, 1), repeat=n):
            U = hess_py.lin_unsat(work, bits)
            unsat_weight = 0
            for ci, lits in enumerate(inst.cl):
                if not any((l > 0 and bits[abs(l) - 1]) or
                           (l < 0 and not bits[abs(l) - 1]) for l in lits):
                    unsat_weight += gamma[ci]
            if U != B_th + 4 * unsat_weight:
                print(f"FALLO identidad en trial {trial}: U={U} "
                      f"vs {B_th + 4*unsat_weight}")
                ok = False
                break
            all_sat = all(
                any((l > 0 and bits[abs(l) - 1]) or
                    (l < 0 and not bits[abs(l) - 1]) for l in lits)
                for lits in inst.cl)
            if (U == B_th) != all_sat:
                print(f"FALLO equivalencia U=B en trial {trial}")
                ok = False
                break
        if not ok:
            break
    print(f"check_weights: {'OK (40 instancias x 2^n asignaciones)' if ok else 'FALLOS'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
