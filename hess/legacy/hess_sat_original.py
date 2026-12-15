#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Oscar Riveros. All rights reserved.
# This source code is proprietary. Unauthorized use, distribution, or
# modification is prohibited without explicit written permission from the
# copyright holder. See LICENSE.txt.
"""HESS-SAT: solver experimental de busqueda local de 3-SAT sobre una linearizacion MAX-LIN2 basado en el algoritmo HESS de Riveros.

Arquitectura:

  * parser y normalizacion de 3-CNF;
  * transformacion de Fourier de Max-3SAT a MAX-LIN2 (con constantes fijas);
  * motor HESS pulido para MAX-LIN2;
  * umbral B = W - 2^(K-1) m; U = B si y solo si la CNF es satisfecha;
  * reparacion/peinado sobre la CNF original;
  * verificacion SAT exclusivamente sobre la CNF original.

La transformacion de Fourier es exacta para el **valor de Max-SAT**:
para toda asignacion, la puntuacion ponderada de la instancia lineal es
4 * (numero de clausulas satisfechas de la CNF), con las constantes fijadas.
No es una reduccion que preserve la satisfacibilidad decisional: el maximo
lineal es 4m si y solo si la CNF es satisfacible, pero resolver MAX-LIN2 de
forma exacta es NP-duro. La fase HESS es heuristica: no se reclama garantia
de aproximacion para MAX-3SAT. Las garantias formales son la sonoridad
(todo modelo se revalida contra la CNF original), la terminacion y la cota
de trabajo del articulo.

Uso:
  python hess_sat.py instancia.cnf
  python hess_sat.py instancia.cnf --all --stats
  python hess_sat.py instancia.cnf --config single
"""

from __future__ import annotations

import argparse
import itertools
import math
import random
import sys
import time
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Iterable, Sequence


class DimacsError(ValueError):
    """Error de formato DIMACS."""


@dataclass(frozen=True)
class Clause:
    literals: tuple[int, ...]
    tautology: bool = False

    @property
    def width(self) -> int:
        return len(self.literals)

    def satisfied(self, bits: Sequence[int]) -> bool:
        if self.tautology:
            return True
        for lit in self.literals:
            value = bits[abs(lit) - 1]
            if (lit > 0 and value) or (lit < 0 and not value):
                return True
        return False


def normalize_clause(literals: Iterable[int]) -> tuple[tuple[int, ...], bool]:
    seen: set[int] = set()
    unique: list[int] = []
    for lit in literals:
        if lit == 0:
            raise DimacsError("literal 0 dentro de una clausula")
        if -lit in seen:
            return tuple(unique), True
        if lit not in seen:
            seen.add(lit)
            unique.append(lit)
    return tuple(unique), False


@dataclass
class CNF:
    n: int
    clauses: list[Clause]
    m: int
    trivial_unsat: bool = False
    proof: str | None = None
    unit_count: int = 0
    binary_count: int = 0
    ternary_count: int = 0
    tautology_count: int = 0

    @property
    def constraints(self) -> list[Clause]:
        return [c for c in self.clauses if not c.tautology]

    def satisfied_count(self, bits: Sequence[int]) -> int:
        return sum(1 for c in self.clauses if c.satisfied(bits))

    def unsatisfied_constraints(self, bits: Sequence[int]) -> list[int]:
        return [
            index
            for index, c in enumerate(self.constraints)
            if not c.satisfied(bits)
        ]

    def evaluate(self, bits: Sequence[int]) -> tuple[int, int]:
        sat = self.satisfied_count(bits)
        return sat, self.m - sat


def parse_dimacs(text: str) -> CNF:
    n: int | None = None
    declared_m: int | None = None
    raw: list[tuple[int, ...]] = []
    current: list[int] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("c"):
            continue
        if stripped.startswith("%"):
            break
        if stripped.startswith("p"):
            parts = stripped.split()
            if len(parts) != 4 or parts[0] != "p" or parts[1] != "cnf":
                raise DimacsError(f"cabecera DIMACS invalida: {stripped!r}")
            if n is not None:
                raise DimacsError("cabecera DIMACS duplicada")
            try:
                n = int(parts[2])
                declared_m = int(parts[3])
            except ValueError as exc:
                raise DimacsError(f"cabecera DIMACS invalida: {stripped!r}") from exc
            if n < 0 or declared_m < 0:
                raise DimacsError("n y m deben ser no negativos")
            continue
        if n is None:
            raise DimacsError("clausula antes de la cabecera p cnf")
        for token in stripped.split():
            try:
                lit = int(token)
            except ValueError as exc:
                raise DimacsError(f"literal invalido: {token!r}") from exc
            if lit == 0:
                raw.append(tuple(current))
                current.clear()
            else:
                if abs(lit) > n:
                    raise DimacsError(f"literal {lit} fuera de 1..{n}")
                current.append(lit)
    if n is None:
        raise DimacsError("falta la cabecera p cnf")
    if current:
        raise DimacsError("la ultima clausula no termina en 0")
    if len(raw) != declared_m:
        raise DimacsError(
            f"la cabecera declara m={declared_m} y hay {len(raw)} clausulas"
        )

    clauses: list[Clause] = []
    units: list[int] = []
    for literals in raw:
        unique, tautology = normalize_clause(literals)
        if len(unique) > 3:
            raise DimacsError(
                f"clausula de ancho {len(unique)}; el parser es para 3-CNF"
            )
        clause = Clause(unique, tautology)
        clauses.append(clause)
        if tautology:
            continue
        if not unique:
            # clausula vacia: prueba directa de insatisfacibilidad
            continue
        if len(unique) == 1:
            units.append(unique[0])
    m = len(clauses)
    cnf = CNF(n=n, clauses=clauses, m=m)
    cnf.tautology_count = sum(1 for c in clauses if c.tautology)
    cnf.unit_count = sum(1 for c in clauses if not c.tautology and c.width == 1)
    cnf.binary_count = sum(1 for c in clauses if not c.tautology and c.width == 2)
    cnf.ternary_count = sum(1 for c in clauses if not c.tautology and c.width == 3)
    if any(not c.tautology and c.width == 0 for c in clauses):
        cnf.trivial_unsat = True
        cnf.proof = "clausula vacia"
    unit_set = set(units)
    for lit in unit_set:
        if -lit in unit_set:
            cnf.trivial_unsat = True
            cnf.proof = f"unidades contradictorias {lit} y {-lit}"
            break
    return cnf


def parse_file(path: str | Path) -> CNF:
    return parse_dimacs(Path(path).read_text(encoding="utf-8-sig", errors="replace"))


# ---------------------------------------------------------------------------
# MAX-LIN2: ecuaciones lineales de tres terminos con dos constantes fijas
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LinEquation:
    terms: tuple[tuple[int, bool], ...]
    rhs: int
    weight: int
    clause_index: int


@dataclass
class MaxLinInstance:
    n_original: int
    n_total: int
    equations: list[LinEquation]
    fixed_bits: tuple[int, int]
    total_weight: int
    baseline: int
    occurrences: list[list[int]] = field(default_factory=list)

    @classmethod
    def from_cnf(
        cls,
        cnf: CNF,
        clause_weights: Sequence[int] | None = None,
    ) -> "MaxLinInstance":
        constraints = cnf.constraints
        if clause_weights is not None and len(clause_weights) != len(constraints):
            raise ValueError("clause_weights debe tener una entrada por clausula")
        n = cnf.n
        n_total = n + 2
        equations: list[LinEquation] = []
        total_weight = 0
        baseline = 0
        for clause_index, clause in enumerate(constraints):
            if clause.tautology or clause.width == 0:
                continue
            literals = clause.literals
            width = len(literals)
            weight_scale = 1 << (3 - width)
            clause_weight = (
                clause_weights[clause_index] if clause_weights is not None else 1
            )
            for subset_size in range(1, width + 1):
                for subset in itertools.combinations(range(width), subset_size):
                    terms: list[tuple[int, bool]] = []
                    for index in subset:
                        lit = literals[index]
                        terms.append((abs(lit) - 1, lit < 0))
                    if subset_size == 1:
                        terms.append((n, False))
                        terms.append((n + 1, False))
                        rhs = 0
                    elif subset_size == 2:
                        terms.append((n, False))
                        rhs = 1
                    else:
                        rhs = 1
                    weight = weight_scale * clause_weight
                    equations.append(
                        LinEquation(tuple(terms), rhs, weight, clause_index)
                    )
                    total_weight += weight
            baseline += ((1 << (width - 1)) - 1) * weight_scale * clause_weight
        occurrences: list[list[int]] = [[] for _ in range(n)]
        for equation_index, equation in enumerate(equations):
            for var, negated in equation.terms:
                if var < n:
                    occurrences[var].append(equation_index)
        return cls(
            n_original=n,
            n_total=n_total,
            equations=equations,
            fixed_bits=(0, 1),
            total_weight=total_weight,
            baseline=baseline,
            occurrences=occurrences,
        )

    def full_bits(self, original: Sequence[int]) -> list[int]:
        return list(original) + list(self.fixed_bits)

    def equation_satisfied(self, equation: LinEquation, bits: Sequence[int]) -> bool:
        parity = 0
        for var, negated in equation.terms:
            parity ^= bits[var] ^ (1 if negated else 0)
        return parity == equation.rhs

    def score(self, original: Sequence[int]) -> int:
        bits = self.full_bits(original)
        return sum(
            equation.weight
            for equation in self.equations
            if self.equation_satisfied(equation, bits)
        )

    def unsatisfied_weight(self, original: Sequence[int]) -> int:
        return self.total_weight - self.score(original)


class MaxLinState:
    """Estado mutable para HESS sobre una instancia MAX-LIN."""

    def __init__(self, instance: MaxLinInstance, original: Sequence[int]):
        self.instance = instance
        self.n = instance.n_original
        self.bits = instance.full_bits(original)
        self.sat: list[bool] = [
            instance.equation_satisfied(equation, self.bits)
            for equation in instance.equations
        ]
        self.unsat = sum(
            equation.weight
            for equation, satisfied in zip(instance.equations, self.sat)
            if not satisfied
        )

    def flip(self, var: int) -> int:
        delta = 0
        for equation_index in self.instance.occurrences[var]:
            equation = self.instance.equations[equation_index]
            if self.sat[equation_index]:
                self.sat[equation_index] = False
                delta += equation.weight
            else:
                self.sat[equation_index] = True
                delta -= equation.weight
        self.bits[var] ^= 1
        return delta

    def original_bits(self) -> list[int]:
        return self.bits[: self.n]


@dataclass
class MaxLinHessResult:
    assignment: list[int]
    cost: int
    steps: int
    improvements: int
    hes_cost: int


def ordered_moves(n: int, order: int):
    if order <= 0:
        return []
    return list(itertools.product(range(n), repeat=order))


def hess_maxlin(
    instance: MaxLinInstance,
    start: Sequence[int],
    order: int,
    variant: str = "inf",
    max_moves: int | None = None,
) -> MaxLinHessResult:
    """HESS para MAX-LIN; `variant` en {classic, inf, inf-break}."""
    if variant not in {"classic", "inf", "inf-break"}:
        raise ValueError("variant debe ser classic, inf o inf-break")
    state = MaxLinState(instance, start)
    initial = state.unsat
    global_best = initial
    global_bits = state.original_bits()
    hes_best = initial
    hes_bits = global_bits[:]
    if initial == instance.baseline:
        return MaxLinHessResult(
            assignment=global_bits,
            cost=initial,
            steps=0,
            improvements=0,
            hes_cost=initial,
        )
    if variant == "classic":
        glb = initial
        top = initial
    else:
        glb = math.inf
        top = math.inf
    moves = ordered_moves(instance.n_original, order)
    steps = 0
    improvements = 0
    stop = False
    while not stop:
        done = True
        restart = False
        for move in moves:
            deltas = [state.flip(var) for var in move]
            loc = state.unsat + sum(deltas)
            steps += 1
            if loc == instance.baseline:
                state.unsat = loc
                if loc < global_best:
                    global_best = loc
                    global_bits = state.original_bits()
                stop = True
                break
            if loc < glb:
                glb = loc
                state.unsat = loc
                if loc < top:
                    done = False
                    top = loc
                    hes_best = loc
                    hes_bits = state.original_bits()
                    improvements += 1
                    if loc < global_best:
                        global_best = loc
                        global_bits = state.original_bits()
                    if variant in {"inf", "inf-break"}:
                        glb = math.inf
                    if variant == "inf-break":
                        restart = True
                        break
            elif loc > glb:
                for var in reversed(move):
                    state.flip(var)
            else:
                state.unsat = loc
            if max_moves is not None and steps >= max_moves:
                stop = True
                break
        if stop:
            break
        if restart:
            continue
        if done:
            break
    return MaxLinHessResult(
        assignment=global_bits,
        cost=global_best,
        steps=steps,
        improvements=improvements,
        hes_cost=hes_best,
    )


@dataclass
class MaxLinPolishResult:
    assignment: list[int]
    cost: int
    steps: int


def polish_maxlin(instance: MaxLinInstance, start: Sequence[int]) -> MaxLinPolishResult:
    """Primer volteo que reduce estrictamente el coste, hasta maximo local."""
    state = MaxLinState(instance, start)
    steps = 0
    if state.unsat == instance.baseline:
        return MaxLinPolishResult(
            assignment=state.original_bits(),
            cost=state.unsat,
            steps=0,
        )
    while state.unsat > instance.baseline:
        for var in range(instance.n_original):
            delta = state.flip(var)
            loc = state.unsat + delta
            if loc < state.unsat:
                state.unsat = loc
                steps += 1
                break
            state.flip(var)
        else:
            return MaxLinPolishResult(
                assignment=state.original_bits(),
                cost=state.unsat,
                steps=steps,
            )
    return MaxLinPolishResult(
        assignment=state.original_bits(),
        cost=state.unsat,
        steps=steps,
    )


# ---------------------------------------------------------------------------
# CNF: evaluacion incremental, peinado y WalkSAT
# ---------------------------------------------------------------------------


class CNFEvaluator:
    def __init__(self, cnf: CNF, bits: Sequence[int]):
        self.cnf = cnf
        self.bits = list(bits)
        self.clauses = cnf.constraints
        self.counts = [0] * len(self.clauses)
        self.sat = [False] * len(self.clauses)
        self.unsat = 0
        self.unsat_set: set[int] = set()
        self.occ: list[list[tuple[int, bool]]] = [[] for _ in range(cnf.n)]
        for ci, clause in enumerate(self.clauses):
            if clause.tautology:
                self.sat[ci] = True
                continue
            for lit in clause.literals:
                self.occ[abs(lit) - 1].append((ci, lit > 0))
        for ci, clause in enumerate(self.clauses):
            count = 0
            for lit in clause.literals:
                value = self.bits[abs(lit) - 1]
                if (lit > 0 and value) or (lit < 0 and not value):
                    count += 1
            self.counts[ci] = count
            self.sat[ci] = count > 0
            if count == 0:
                self.unsat += 1
                self.unsat_set.add(ci)

    def flip(self, var: int) -> int:
        old_unsat = self.unsat
        value = self.bits[var]
        for ci, positive in self.occ[var]:
            count = self.counts[ci]
            literal_true = (value == 1) if positive else (value == 0)
            if literal_true:
                new_count = count - 1
            else:
                new_count = count + 1
            if count == 0 and new_count > 0:
                self.unsat -= 1
                self.unsat_set.discard(ci)
            elif count > 0 and new_count == 0:
                self.unsat += 1
                self.unsat_set.add(ci)
            self.counts[ci] = new_count
            self.sat[ci] = new_count > 0
        self.bits[var] ^= 1
        return self.unsat - old_unsat

    def assignment(self) -> list[int]:
        return self.bits[:]


@dataclass
class CNFPolishResult:
    assignment: list[int]
    cost: int
    steps: int


def polish_cnf(cnf: CNF, start: Sequence[int]) -> CNFPolishResult:
    evaluator = CNFEvaluator(cnf, start)
    steps = 0
    while True:
        for var in range(cnf.n):
            delta = evaluator.flip(var)
            if delta < 0:
                steps += 1
                break
            evaluator.flip(var)
        else:
            return CNFPolishResult(
                assignment=evaluator.assignment(),
                cost=evaluator.unsat,
                steps=steps,
            )


@dataclass
class WalkResult:
    assignment: list[int]
    cost: int
    steps: int


def walksat(
    cnf: CNF,
    start: Sequence[int],
    rng: random.Random,
    max_flips: int,
    noise: float = 0.5,
) -> WalkResult:
    evaluator = CNFEvaluator(cnf, start)
    best_bits = evaluator.assignment()
    best_unsat = evaluator.unsat
    for step in range(max_flips):
        if evaluator.unsat == 0:
            return WalkResult(evaluator.assignment(), 0, step)
        ci = rng.choice(tuple(evaluator.unsat_set))
        clause = evaluator.clauses[ci]
        variables = [abs(lit) - 1 for lit in clause.literals]
        if not variables:
            break
        if rng.random() < noise:
            var = rng.choice(variables)
        else:
            best_var = variables[0]
            best_delta = None
            for candidate in variables:
                delta = evaluator.flip(candidate)
                if best_delta is None or delta < best_delta:
                    best_var = candidate
                    best_delta = delta
                evaluator.flip(candidate)
            var = best_var
        evaluator.flip(var)
        if evaluator.unsat < best_unsat:
            best_unsat = evaluator.unsat
            best_bits = evaluator.assignment()
    return WalkResult(best_bits, best_unsat, max_flips)


# ---------------------------------------------------------------------------
# Solver experimental
# ---------------------------------------------------------------------------


@dataclass
class SolverConfig:
    orders: tuple[int, ...] = (1, 2)
    restarts: int = 3
    seed: int = 0
    variant: str = "inf"
    use_repair: bool = True
    walk_flips: int = 0
    adaptive: bool = False
    max_clause_weight: int = 8
    start: str = "random"
    time_limit: float | None = None
    max_moves: int | None = None
    max_order_vars: int = 30


@dataclass
class SolveResult:
    status: str
    assignment: list[int]
    satisfied: int
    m: int
    best_assignment: list[int]
    best_satisfied: int
    time: float
    steps: int
    proof: str | None = None
    history: list[dict] = field(default_factory=list)


def verify_sat(cnf: CNF, bits: Sequence[int]) -> bool:
    return len(bits) == cnf.n and cnf.satisfied_count(bits) == cnf.m


def dimacs_model(assignment: Sequence[int]) -> str:
    literals = " ".join(
        str(index + 1 if bit else -(index + 1))
        for index, bit in enumerate(assignment)
    )
    return f"v {literals} 0" if literals else "v 0"


def solve(cnf: CNF, config: SolverConfig | None = None) -> SolveResult:
    config = config or SolverConfig()
    started = time.perf_counter()
    if cnf.trivial_unsat:
        bits = [0] * cnf.n
        return SolveResult(
            status="UNSAT",
            assignment=bits,
            satisfied=cnf.satisfied_count(bits),
            m=cnf.m,
            best_assignment=bits,
            best_satisfied=cnf.satisfied_count(bits),
            time=time.perf_counter() - started,
            steps=0,
            proof=cnf.proof,
        )
    if cnf.m == 0:
        bits = [0] * cnf.n
        return SolveResult(
            status="SAT",
            assignment=bits,
            satisfied=0,
            m=0,
            best_assignment=bits,
            best_satisfied=0,
            time=time.perf_counter() - started,
            steps=0,
        )
    rng = random.Random(config.seed)
    constraints = cnf.constraints
    clause_weights = [1] * len(constraints)
    best_bits = [0] * cnf.n
    best_satisfied = cnf.satisfied_count(best_bits)
    if best_satisfied == cnf.m:
        return SolveResult(
            status="SAT",
            assignment=best_bits,
            satisfied=best_satisfied,
            m=cnf.m,
            best_assignment=best_bits,
            best_satisfied=best_satisfied,
            time=time.perf_counter() - started,
            steps=0,
        )
    total_steps = 0
    history: list[dict] = []

    def consider(bits: list[int], phase: str) -> bool:
        nonlocal best_bits, best_satisfied
        satisfied = cnf.satisfied_count(bits)
        if satisfied > best_satisfied:
            best_satisfied = satisfied
            best_bits = bits[:]
        if satisfied == cnf.m and verify_sat(cnf, bits):
            return True
        history.append(
            {"phase": phase, "satisfied": satisfied, "m": cnf.m}
        )
        return False

    for restart in range(max(1, config.restarts)):
        if config.time_limit is not None and time.perf_counter() - started > config.time_limit:
            break
        instance = MaxLinInstance.from_cnf(cnf, clause_weights)
        if config.start == "zeros":
            start = [0] * cnf.n
        elif config.start == "best":
            start = best_bits[:]
            for i in range(cnf.n):
                if rng.random() < 0.1:
                    start[i] ^= 1
        else:
            start = [rng.getrandbits(1) for _ in range(cnf.n)]
        for order in config.orders:
            if order < 1:
                continue
            if cnf.n**order > 2_000_000:
                continue
            if order >= 3 and cnf.n > config.max_order_vars:
                continue
            hess = hess_maxlin(
                instance,
                start,
                order,
                variant=config.variant,
                max_moves=config.max_moves,
            )
            total_steps += hess.steps
            polished = polish_maxlin(instance, hess.assignment)
            total_steps += polished.steps
            candidate = polished.assignment[: cnf.n]
            if consider(candidate, f"maxlin-order{order}"):
                return SolveResult(
                    status="SAT",
                    assignment=candidate,
                    satisfied=cnf.m,
                    m=cnf.m,
                    best_assignment=candidate,
                    best_satisfied=cnf.m,
                    time=time.perf_counter() - started,
                    steps=total_steps,
                    history=history,
                )
            if config.use_repair:
                flips = config.walk_flips or max(100, 20 * cnf.n)
                walk = walksat(cnf, candidate, rng, flips)
                total_steps += walk.steps
                if consider(walk.assignment, f"walksat-order{order}"):
                    return SolveResult(
                        status="SAT",
                        assignment=walk.assignment,
                        satisfied=cnf.m,
                        m=cnf.m,
                        best_assignment=walk.assignment,
                        best_satisfied=cnf.m,
                        time=time.perf_counter() - started,
                        steps=total_steps,
                        history=history,
                    )
            # Pulido CNF final desde el mejor modelo observado (HESS.tex, Algoritmo 2).
            polished_cnf = polish_cnf(cnf, best_bits)
            total_steps += polished_cnf.steps
            if consider(polished_cnf.assignment, f"cnf-order{order}"):
                return SolveResult(
                    status="SAT",
                    assignment=polished_cnf.assignment,
                    satisfied=cnf.m,
                    m=cnf.m,
                    best_assignment=polished_cnf.assignment,
                    best_satisfied=cnf.m,
                    time=time.perf_counter() - started,
                    steps=total_steps,
                    history=history,
                )
            if config.adaptive:
                for index in cnf.unsatisfied_constraints(best_bits):
                    clause_weights[index] = min(
                        config.max_clause_weight, clause_weights[index] + 1
                    )
            if config.time_limit is not None and time.perf_counter() - started > config.time_limit:
                break
        if config.time_limit is not None and time.perf_counter() - started > config.time_limit:
            break

    return SolveResult(
        status="UNKNOWN",
        assignment=best_bits,
        satisfied=best_satisfied,
        m=cnf.m,
        best_assignment=best_bits,
        best_satisfied=best_satisfied,
        time=time.perf_counter() - started,
        steps=total_steps,
        history=history,
    )


@dataclass
class PortfolioConfig:
    seed: int = 0
    time_limit: float | None = None
    run_all: bool = False
    verbose: bool = False


def portfolio_configs(seed: int = 0) -> dict[str, SolverConfig]:
    return {
        "single": SolverConfig(
            orders=(1,),
            restarts=1,
            use_repair=False,
            adaptive=False,
            start="zeros",
            seed=seed,
            max_order_vars=30,
        ),
        "restarts": SolverConfig(
            orders=(1,),
            restarts=8,
            use_repair=False,
            adaptive=False,
            start="random",
            seed=seed + 1,
            max_order_vars=30,
        ),
        "orders": SolverConfig(
            orders=(1, 2, 3),
            restarts=3,
            use_repair=False,
            adaptive=False,
            start="random",
            seed=seed + 2,
            max_order_vars=30,
        ),
        "adaptive": SolverConfig(
            orders=(1, 2, 3),
            restarts=6,
            use_repair=True,
            adaptive=True,
            start="random",
            seed=seed + 3,
            max_order_vars=30,
        ),
    }


def portfolio_solve(cnf: CNF, config: PortfolioConfig | None = None) -> SolveResult:
    """Ejecuta todas las configuraciones y conserva la mejor solucion."""
    config = config or PortfolioConfig()
    started = time.perf_counter()
    if cnf.trivial_unsat or cnf.m == 0:
        return solve(cnf, SolverConfig())
    best: SolveResult | None = None
    history: list[dict] = []
    total_steps = 0
    for name, preset in portfolio_configs(config.seed).items():
        if config.time_limit is not None:
            remaining = config.time_limit - (time.perf_counter() - started)
            if remaining <= 0:
                break
            preset = replace(preset, time_limit=remaining)
        else:
            preset = replace(preset, time_limit=None)
        result = solve(cnf, preset)
        total_steps += result.steps
        history.append(
            {
                "config": name,
                "status": result.status,
                "satisfied": result.satisfied,
                "m": result.m,
                "time": result.time,
                "steps": result.steps,
            }
        )
        if config.verbose:
            print(
                f"c {name:9s} estado={result.status} "
                f"satisfechas={result.satisfied}/{result.m} "
                f"pasos={result.steps} tiempo={result.time:.4f}s",
                file=sys.stderr,
            )
        if best is None or result.best_satisfied > best.best_satisfied:
            best = result
        if result.status == "UNSAT":
            return result
        if result.status == "SAT" and not config.run_all:
            return SolveResult(
                status="SAT",
                assignment=result.assignment,
                satisfied=result.m,
                m=cnf.m,
                best_assignment=result.assignment,
                best_satisfied=cnf.m,
                time=time.perf_counter() - started,
                steps=total_steps,
                history=history,
            )
        if config.time_limit is not None and time.perf_counter() - started > config.time_limit:
            break
    assert best is not None
    if best.status == "SAT":
        return SolveResult(
            status="SAT",
            assignment=best.assignment,
            satisfied=cnf.m,
            m=cnf.m,
            best_assignment=best.assignment,
            best_satisfied=cnf.m,
            time=time.perf_counter() - started,
            steps=total_steps,
            history=history,
        )
    return SolveResult(
        status="UNKNOWN",
        assignment=best.best_assignment,
        satisfied=best.best_satisfied,
        m=cnf.m,
        best_assignment=best.best_assignment,
        best_satisfied=best.best_satisfied,
        time=time.perf_counter() - started,
        steps=total_steps,
        history=history,
    )


def selftest() -> int:
    cases = [
        ("sat", "p cnf 3 3\n1 0\n-1 2 0\n2 3 0\n", "SAT"),
        (
            "unsat",
            "p cnf 3 8\n"
            "1 2 3 0\n1 2 -3 0\n1 -2 3 0\n1 -2 -3 0\n"
            "-1 2 3 0\n-1 2 -3 0\n-1 -2 3 0\n-1 -2 -3 0\n",
            "UNKNOWN",
        ),
        ("trivial", "p cnf 2 2\n1 0\n-1 0\n", "UNSAT"),
    ]
    failed = 0
    for name, text, expected in cases:
        cnf = parse_dimacs(text)
        result = portfolio_solve(
            cnf, PortfolioConfig(seed=1, time_limit=5.0, run_all=False)
        )
        ok = result.status == expected
        if result.status == "SAT":
            ok = ok and verify_sat(cnf, result.assignment)
        print(
            f"[{'OK' if ok else 'FALLO'}] {name}: {result.status} "
            f"({result.satisfied}/{result.m})"
        )
        if not ok:
            failed += 1
    print(f"selftest: {len(cases)-failed}/{len(cases)} casos OK")
    return 0 if failed == 0 else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Solver experimental 3-SAT autocontenido: HESS pulido sobre una "
            "linearizacion MAX-LIN2."
        )
    )
    parser.add_argument("cnf", nargs="?", help="fichero DIMACS 3-CNF")
    parser.add_argument(
        "--config",
        choices=["portfolio", "single", "restarts", "orders", "adaptive"],
        default="portfolio",
        help="portfolio ejecuta las cuatro configuraciones (por defecto)",
    )
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--time-limit", type=float, default=None)
    parser.add_argument(
        "--all",
        action="store_true",
        help="en portfolio, ejecutar todas las configuraciones aunque haya SAT",
    )
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--stats", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.cnf is None:
        parser.error("falta el fichero CNF, o use --selftest")
    try:
        cnf = parse_file(args.cnf)
    except (OSError, DimacsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.config == "portfolio":
        result = portfolio_solve(
            cnf,
            PortfolioConfig(
                seed=args.seed,
                time_limit=args.time_limit,
                run_all=args.all,
                verbose=args.stats,
            ),
        )
    else:
        presets = portfolio_configs(args.seed)
        result = solve(cnf, presets[args.config])
    if args.stats:
        print(
            f"estado={result.status} satisfechas={result.satisfied}/{result.m} "
            f"pasos={result.steps} tiempo={result.time:.4f}s",
            file=sys.stderr,
        )
        if result.proof:
            print(f"prueba={result.proof}", file=sys.stderr)
    if result.status == "SAT":
        verified = verify_sat(cnf, result.assignment)
        if verified:
            print("c VERIFIED")
        else:
            print("c error: el modelo no satisface la CNF", file=sys.stderr)
            return 1
        print("s SATISFIABLE")
        print(dimacs_model(result.assignment))
        return 10
    if result.status == "UNSAT":
        print("s UNSATISFIABLE")
        return 20
    print("s UNKNOWN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())





