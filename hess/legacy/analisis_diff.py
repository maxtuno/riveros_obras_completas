#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Auditoria comparativa hess_sat.py (nuevo) vs hess_sat_original.py (original).

Verifica:
  (A) Docstring nuevo: "la puntuacion ponderada lineal es 4 * clausulas
      satisfechas" y "U = B si y solo si la CNF es satisfecha".
  (B) Equivalencia semantica de las optimizaciones CSR:
      CNFEvaluator nuevo vs original, y MaxLinState nuevo vs original,
      sobre secuencias aleatorias de flips.
  (C) Docstring nuevo: "la garantia formal de 3/4 de MAX-3SAT se obtiene
      del peinado final sobre la CNF" -> busca optimos locales de
      polish_cnf con razon satisfechas/m < 3/4.
  (D) Docstring nuevo de polish_cnf: "el punto final (maximo local) y por
      tanto la calidad del resultado son los mismos que en el barrido
      completo" -> compara coste final de ambas variantes de peinado.

Semilla fija: 0. Solo evidencias empiricas; nada de esto es una prueba.
"""
import itertools
import random

import hess_sat as NEW
import hess_sat_original as OLD


def random_cnf(rng, n_max=4, m_max=5):
    n = rng.randint(1, n_max)
    m = rng.randint(1, m_max)
    lines = []
    for _ in range(m):
        k = rng.randint(1, 3)
        vars_ = rng.sample(range(1, n + 1), k)
        lits = [v if rng.random() < 0.5 else -v for v in vars_]
        lines.append(" ".join(map(str, lits)) + " 0")
    text = f"p cnf {n} {m}\n" + "\n".join(lines) + "\n"
    return NEW.parse_dimacs(text), text


def check_A():
    print("== (A) identidad score == 4*satisfechas y umbral U == B ==")
    rng = random.Random(0)
    viol_score = 0
    viol_threshold = 0
    ejemplo_score = None
    ejemplo_umbral = None
    for _ in range(300):
        cnf, text = random_cnf(rng)
        if cnf.trivial_unsat:
            continue
        inst = NEW.MaxLinInstance.from_cnf(cnf)
        for bits in itertools.product([0, 1], repeat=cnf.n):
            bits = list(bits)
            s = inst.score(bits)
            sat = cnf.satisfied_count(bits)
            if s != 4 * sat:
                viol_score += 1
                if ejemplo_score is None:
                    ejemplo_score = (text.replace("\n", " "), bits, s, sat)
            unsat = inst.unsatisfied_weight(bits)
            if unsat == inst.baseline and sat != cnf.m:
                viol_threshold += 1
                if ejemplo_umbral is None:
                    ejemplo_umbral = (text.replace("\n", " "), bits, unsat,
                                      inst.baseline, sat, cnf.m)
    print(f"  asignaciones con score != 4*satisfechas: {viol_score}")
    if ejemplo_score:
        print(f"    ejemplo: {ejemplo_score[0]} bits={ejemplo_score[1]} "
              f"score={ejemplo_score[2]} sat={ejemplo_score[3]}")
    print(f"  asignaciones con U == B pero CNF NO satisfecha: {viol_threshold}")
    if ejemplo_umbral:
        print(f"    ejemplo: {ejemplo_umbral[0]} bits={ejemplo_umbral[1]} "
              f"U={ejemplo_umbral[2]} B={ejemplo_umbral[3]} "
              f"sat={ejemplo_umbral[4]}/{ejemplo_umbral[5]}")
    # distribucion de puntuacion por clausula de ancho 3
    print("  puntuacion por clausula de ancho 3 segun #literales verdaderos:")
    cnf3 = NEW.parse_dimacs("p cnf 3 1\n1 2 3 0\n")
    inst3 = NEW.MaxLinInstance.from_cnf(cnf3)
    for bits in itertools.product([0, 1], repeat=3):
        t = sum(bits)
        print(f"    bits={bits} (#verdaderos={t}) score={inst3.score(list(bits))}")


def check_B():
    print("== (B) equivalencia CSR: nuevo vs original ==")
    rng = random.Random(1)
    mismatches = 0
    for _ in range(100):
        cnf, _ = random_cnf(rng, n_max=5, m_max=8)
        bits = [rng.getrandbits(1) for _ in range(cnf.n)]
        e_new = NEW.CNFEvaluator(cnf, bits)
        e_old = OLD.CNFEvaluator(cnf, bits)
        for _ in range(50):
            v = rng.randrange(cnf.n)
            d_new = e_new.flip(v)
            d_old = e_old.flip(v)
            if (d_new != d_old or e_new.unsat != e_old.unsat
                    or e_new.counts != e_old.counts
                    or e_new.bits != e_old.bits
                    or e_new.unsat_set != e_old.unsat_set):
                mismatches += 1
                break
        # MaxLinState
        inst_new = NEW.MaxLinInstance.from_cnf(cnf)
        inst_old = OLD.MaxLinInstance.from_cnf(cnf)
        st_new = NEW.MaxLinState(inst_new, bits)
        st_old = OLD.MaxLinState(inst_old, bits)
        if st_new.unsat != st_old.unsat or st_new.bits != st_old.bits:
            mismatches += 1
        for _ in range(50):
            v = rng.randrange(cnf.n)
            dn = st_new.flip(v)
            do = st_old.flip(v)
            if dn != do or st_new.bits != st_old.bits:
                mismatches += 1
                break
    print(f"  discrepancias en 100 instancias x 50 flips: {mismatches}")


def check_C():
    print("== (C) optimos locales de polish_cnf: razon satisfechas/m ==")
    rng = random.Random(2)
    peor = 1.0
    peor_inst = None
    bajo_3_4 = 0
    bajo_2_3 = 0
    total = 0
    for _ in range(400):
        cnf, text = random_cnf(rng, n_max=6, m_max=12)
        if cnf.trivial_unsat:
            continue
        for _ in range(5):
            bits = [rng.getrandbits(1) for _ in range(cnf.n)]
            res = NEW.polish_cnf(cnf, bits)
            total += 1
            razon = (cnf.m - res.cost) / cnf.m
            if razon < 0.75:
                bajo_3_4 += 1
            if razon < 2 / 3:
                bajo_2_3 += 1
            if razon < peor:
                peor = razon
                peor_inst = (text.replace("\n", " "), res.cost, cnf.m)
    print(f"  optimos locales analizados: {total}")
    print(f"  con razon < 3/4: {bajo_3_4}   con razon < 2/3: {bajo_2_3}")
    print(f"  peor razon observada: {peor:.4f}  ({peor_inst})")


def check_D():
    print("== (D) polish_cnf nuevo (cola) vs original (barrido completo) ==")
    rng = random.Random(3)
    distintos = 0
    total = 0
    for _ in range(200):
        cnf, _ = random_cnf(rng, n_max=6, m_max=12)
        if cnf.trivial_unsat:
            continue
        bits = [rng.getrandbits(1) for _ in range(cnf.n)]
        r_new = NEW.polish_cnf(cnf, bits)
        r_old = OLD.polish_cnf(cnf, bits)
        total += 1
        if r_new.cost != r_old.cost:
            distintos += 1
    print(f"  instancias: {total}, con coste final distinto: {distintos}")


if __name__ == "__main__":
    check_A()
    check_B()
    check_C()
    check_D()
