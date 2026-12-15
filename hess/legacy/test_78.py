#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pruebas de la cota 7/8 de la asignacion inicial aleatoria en HESS.

Experimentos:
  (E1) Verificacion exacta de la esperanza: para cada clausula de ancho k,
       E[satisfecha bajo asignacion uniforme] = 1 - 2^-k. Se muestrean
       asignaciones y se contrasta con la esperanza teorica (test z).
  (E2) Barrido de densidad: instancias 3-CNF aleatorias con m = alpha*n,
       alpha en {2, 4.3, 6, 8, 10}. Para cada alpha:
         - 200 asignaciones aleatorias: media y desviacion de satisfechas;
         - HESS (config 'single', order 1) desde asignacion aleatoria:
           media de satisfechas al salir de HESS.
       Se contrasta la media inicial contra 7/8 (test z) y se compara
       HESS contra la partida.
  (E3) Reproducibilidad: misma semilla => misma instancia y misma partida.

Uso: python test_78.py
"""
from __future__ import annotations

import math
import random
import statistics

from generador_cnf import generate_instance, render_dimacs
from hess_sat import (
    CNF,
    MaxLinInstance,
    SolverConfig,
    hess_maxlin,
    parse_dimacs,
    random_start,
)


def z_test(mean: float, expected: float, sd: float, n: int) -> float:
    """Estadistico z de la media muestral contra un valor esperado."""
    if sd == 0:
        return 0.0
    return (mean - expected) / (sd / math.sqrt(n))


def e1_esperanza_exacta() -> None:
    rng = random.Random(0)
    n, m, trials = 12, 600, 20_000
    inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=1)
    cnf = parse_dimacs(render_dimacs(inst))
    for k in (1, 2, 3):
        clauses = [c for c in cnf.constraints if c.width == k]
        if not clauses:
            continue
        expected = 1 - 2 ** (-k)
        total = 0
        for _ in range(trials):
            bits = random_start(n, rng)
            total += sum(1 for c in clauses if c.satisfied(bits))
        mean = total / (trials * len(clauses))  # fraccion por clausula
        # varianza teorica de la fraccion satisfecha por clausula (Bernoulli)
        sd = math.sqrt(expected * (1 - expected) / (trials * len(clauses)))
        z = (mean - expected) / sd
        assert abs(z) < 4, (k, mean, expected, z)
        print(f"[OK] E1 ancho k={k}: media={mean:.4f} esperada={expected:.4f} "
              f"z={z:+.2f} ({trials} asignaciones)")


def e2_barrido_densidad() -> None:
    rng = random.Random(7)
    alphas = [2.0, 4.3, 6.0, 8.0, 10.0]
    n = 60
    trials = 200
    print(f"# E2: n={n}, {trials} asignaciones por punto, "
          f"HESS config 'single' (order 1, sin reparacion)")
    for alpha in alphas:
        m = int(alpha * n)
        inst = generate_instance(n=n, m=m, width_min=3, width_max=3,
                                 seed=1000 + int(alpha * 10))
        cnf = parse_dimacs(render_dimacs(inst))
        # partida aleatoria
        sat_counts = []
        for _ in range(trials):
            bits = random_start(n, rng)
            sat_counts.append(cnf.satisfied_count(bits))
        mean = statistics.mean(sat_counts)
        sd = statistics.stdev(sat_counts)
        expected = m * (1 - 2 ** -3)
        z = z_test(mean, expected, sd, trials)
        # HESS desde asignacion aleatoria (config single)
        lin = MaxLinInstance.from_cnf(cnf)
        hess_sats = []
        for _ in range(trials):
            start = random_start(n, rng)
            res = hess_maxlin(lin, start, order=1, variant="inf", rng=rng)
            hess_sats.append(cnf.satisfied_count(res.assignment))
        hmean = statistics.mean(hess_sats)
        hsd = statistics.stdev(hess_sats)
        print(f"alpha={alpha:4.1f} m={m:4d} | partida: media={mean:7.2f} "
              f"sd={sd:5.2f} (7/8*m={expected:7.2f}, z={z:+5.2f}) | "
              f"HESS: media={hmean:7.2f} sd={hsd:5.2f} "
              f"({(hmean / m):.4f} de m)")
        assert abs(z) < 4, (alpha, mean, expected, z)
        assert hmean >= mean - 1e-9, (alpha, hmean, mean)
    print("[OK] E2: medias iniciales consistentes con 7/8 (|z|<4) y "
          "HESS >= partida en media")


def e3_reproducibilidad() -> None:
    inst_a = generate_instance(n=20, m=80, width_min=3, width_max=3, seed=5)
    inst_b = generate_instance(n=20, m=80, width_min=3, width_max=3, seed=5)
    assert render_dimacs(inst_a) == render_dimacs(inst_b)
    rng1 = random.Random(9)
    rng2 = random.Random(9)
    assert random_start(20, rng1) == random_start(20, rng2)
    print("[OK] E3: misma semilla => misma instancia y misma partida")


def main() -> int:
    e1_esperanza_exacta()
    e2_barrido_densidad()
    e3_reproducibilidad()
    print("test_78: todas las pruebas OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())