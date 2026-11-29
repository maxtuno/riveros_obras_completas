#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Oscar Riveros. All rights reserved.
# This source code is proprietary. Unauthorized use, distribution, or
# modification is prohibited without explicit written permission from the
# copyright holder. See LICENSE.txt.
"""Generador aleatorio de instancias CNF en formato DIMACS.

Genera una secuencia de m clausulas sobre n variables declaradas. Por defecto
cada clausula tiene exactamente 3 literales sobre variables distintas, con
signos aleatorios. El ancho puede fijarse o muestrearse en un rango. Todas las
decisiones aleatorias dependen de --seed.

Modos utiles:
  * --planted-model: elige un modelo y construye cada clausula de modo que ese
    modelo la satisfaga; la instancia resultante es satisfacible por
    construccion. La asignacion se escribe en un comentario DIMACS.
  * --model BITS: usa un modelo explicito (implica --planted-model).
  * --unique: evita clausulas duplicadas (comparadas como conjuntos de
    literales).
  * --with-tautology y --with-empty-clause: anaden una clausula forzada de cada
    tipo; cuentan dentro de m. La clausula vacia vuelve la instancia
    insatisfacible.
  * --stats: resumen por stderr sin contaminar el DIMACS de stdout.

Uso:
  python docs/riveros/generador_cnf.py --n 12 --m 51 --seed 0 > instancia.cnf
  python docs/riveros/generador_cnf.py --n 8 --m 20 --width 3 --planted-model --stats
  python docs/riveros/generador_cnf.py --n 10 --m 30 --seed 7 --output instancia.cnf
  python docs/riveros/generador_cnf.py --n 6 --m 20 --width 2 --unique --stats
  python docs/riveros/generador_cnf.py --selftest

Si no se da --seed, se genera una semilla de 64 bits y se escribe en el
comentario 'c seed' del DIMACS; con esa semilla la instancia se reproduce.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
import secrets
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DEFAULT_N = 12
DEFAULT_M = 51
DEFAULT_WIDTH = 3


class GenerationError(ValueError):
    pass


def canonical_clause(literals: Iterable[int]) -> tuple[int, ...]:
    return tuple(sorted(literals, key=lambda lit: (abs(lit), lit)))


def is_tautology(clause: Iterable[int]) -> bool:
    lits = set(clause)
    return any(-lit in lits for lit in lits)


def clause_satisfied(clause: Iterable[int], model: str) -> bool:
    for lit in clause:
        value = model[abs(lit) - 1]
        if (lit > 0 and value == "1") or (lit < 0 and value == "0"):
            return True
    return False


def model_satisfies(clauses: Iterable[Iterable[int]], model: str) -> bool:
    return all(clause_satisfied(clause, model) for clause in clauses)


def validate_model(model: str, n: int) -> None:
    if len(model) != n:
        raise GenerationError(f"el modelo debe tener {n} bits, no {len(model)}")
    if any(bit not in "01" for bit in model):
        raise GenerationError("el modelo solo admite los caracteres 0 y 1")


def random_model(n: int, rng) -> str:
    return "".join("1" if rng.getrandbits(1) else "0" for _ in range(n))


def random_clause(
    n: int, width: int, rng, planted_model: str | None = None
) -> tuple[int, ...]:
    """Genera una clausula con variables distintas y signos aleatorios."""
    variables = rng.sample(range(1, n + 1), width)
    if planted_model is not None and width > 0:
        guard = rng.randrange(width)
        literals = []
        for index, var in enumerate(variables):
            if index == guard:
                positive = planted_model[var - 1] == "1"
            else:
                positive = bool(rng.getrandbits(1))
            literals.append(var if positive else -var)
    else:
        literals = [
            var if rng.getrandbits(1) else -var
            for var in variables
        ]
    return canonical_clause(literals)


def unique_capacity_ge(
    n: int, width_min: int, width_max: int, bound: int
) -> bool:
    """Indica si hay al menos 'bound' clausulas distintas en el rango de anchos."""
    if bound <= 0:
        return True
    total = 0
    for width in range(width_min, width_max + 1):
        total += math.comb(n, width) << width
        if total >= bound:
            return True
    return False


@dataclass
class GeneratedInstance:
    n: int
    clauses: list[tuple[int, ...]]
    seed: int
    width_min: int
    width_max: int
    model: str | None
    unique: bool
    forced_tautology: bool
    forced_empty: bool

    @property
    def m(self) -> int:
        return len(self.clauses)


def validate_parameters(
    n: int,
    m: int,
    width_min: int,
    width_max: int,
    planted: bool,
    unique: bool,
    with_tautology: bool,
    with_empty_clause: bool,
    model: str | None,
) -> None:
    if n < 0:
        raise GenerationError("n debe ser no negativo")
    if m < 0:
        raise GenerationError("m debe ser no negativo")
    if width_min < 0:
        raise GenerationError("--width debe ser no negativo")
    if width_max < width_min:
        raise GenerationError("--width-max debe ser mayor o igual que --width")
    if width_max > n:
        raise GenerationError(
            f"un ancho de {width_max} excede n={n}; "
            "las clausulas usan variables distintas"
        )
    forced = int(with_tautology) + int(with_empty_clause)
    if m < forced:
        raise GenerationError(
            f"m={m} no alcanza para las {forced} clausulas forzadas"
        )
    if planted and with_empty_clause:
        raise GenerationError(
            "una clausula vacia y un modelo plantado son incompatibles"
        )
    if planted and width_min == 0:
        raise GenerationError(
            "un modelo plantado requiere ancho minimo al menos 1"
        )
    if with_tautology and n == 0:
        raise GenerationError("no hay variables para una tautologia")
    if model is not None:
        validate_model(model, n)
    if unique and not unique_capacity_ge(
        n, width_min, width_max, m - forced
    ):
        raise GenerationError(
            "no hay suficientes clausulas distintas en el rango de anchos"
        )


def generate_instance(
    n: int = DEFAULT_N,
    m: int = DEFAULT_M,
    width_min: int = DEFAULT_WIDTH,
    width_max: int | None = None,
    seed: int | None = None,
    planted: bool = False,
    model: str | None = None,
    unique: bool = False,
    with_tautology: bool = False,
    with_empty_clause: bool = False,
) -> GeneratedInstance:
    """Construye la instancia aleatoria; todas las elecciones usan 'seed'."""
    if width_max is None:
        width_max = width_min
    planted = planted or model is not None
    validate_parameters(
        n,
        m,
        width_min,
        width_max,
        planted,
        unique,
        with_tautology,
        with_empty_clause,
        model,
    )

    if seed is None:
        seed = secrets.randbits(64)
    rng = random.Random(seed)

    planted_model = None
    if planted:
        planted_model = model if model is not None else random_model(n, rng)

    forced_clauses: list[tuple[int, ...]] = []
    if with_tautology:
        var = rng.randrange(1, n + 1)
        forced_clauses.append(canonical_clause([var, -var]))
    if with_empty_clause:
        forced_clauses.append(())

    random_m = m - len(forced_clauses)
    seen = set(canonical_clause(clause) for clause in forced_clauses)
    clauses: list[tuple[int, ...]] = []
    attempts = 0
    max_attempts = max(10_000, 200 * max(1, random_m))
    while len(clauses) < random_m:
        width = rng.randint(width_min, width_max)
        clause = random_clause(n, width, rng, planted_model)
        key = canonical_clause(clause)
        if unique and key in seen:
            attempts += 1
            if attempts > max_attempts:
                raise GenerationError(
                    "no se pudieron generar suficientes clausulas unicas; "
                    "reduzca m o amplie n o el rango de anchos"
                )
            continue
        if unique:
            seen.add(key)
        clauses.append(clause)

    clauses.extend(forced_clauses)
    return GeneratedInstance(
        n=n,
        clauses=clauses,
        seed=seed,
        width_min=width_min,
        width_max=width_max,
        model=planted_model,
        unique=unique,
        forced_tautology=with_tautology,
        forced_empty=with_empty_clause,
    )


def render_dimacs(instance: GeneratedInstance) -> str:
    lines = [
        "c generador_cnf.py",
        f"c seed {instance.seed}",
        f"c n {instance.n}",
        f"c m {instance.m}",
        (
            f"c width {instance.width_min}"
            if instance.width_min == instance.width_max
            else f"c width {instance.width_min}..{instance.width_max}"
        ),
        f"c unique {int(instance.unique)}",
        f"c forced_tautology {int(instance.forced_tautology)}",
        f"c forced_empty {int(instance.forced_empty)}",
    ]
    if instance.model is not None:
        lines.append(f"c model {instance.model}")
    lines.append(f"p cnf {instance.n} {instance.m}")
    for clause in instance.clauses:
        if clause:
            lines.append(" ".join(str(lit) for lit in clause) + " 0")
        else:
            lines.append("0")
    return "\n".join(lines) + "\n"


def instance_summary(instance: GeneratedInstance, text: str) -> dict:
    widths = Counter(len(clause) for clause in instance.clauses)
    keys = {canonical_clause(clause) for clause in instance.clauses}
    model_ok = (
        model_satisfies(instance.clauses, instance.model)
        if instance.model is not None
        else None
    )
    return {
        "n": instance.n,
        "m": instance.m,
        "seed": instance.seed,
        "width_min": instance.width_min,
        "width_max": instance.width_max,
        "widths": {str(width): count for width, count in sorted(widths.items())},
        "unique": instance.unique,
        "duplicates": instance.m - len(keys),
        "tautologies": sum(1 for clause in instance.clauses if is_tautology(clause)),
        "empty_clauses": sum(1 for clause in instance.clauses if not clause),
        "forced_tautology": instance.forced_tautology,
        "forced_empty": instance.forced_empty,
        "model": instance.model,
        "model_satisfies": model_ok,
        "bytes": len(text.encode("utf-8")),
        "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
    }


def print_summary(summary: dict, destination: str = "<stdout>") -> None:
    widths = ", ".join(
        f"{width}:{count}"
        for width, count in sorted(
            summary["widths"].items(), key=lambda item: int(item[0])
        )
    )
    print(f"destino: {destination}", file=sys.stderr)
    print(
        f"n={summary['n']} m={summary['m']} semilla={summary['seed']}",
        file=sys.stderr,
    )
    print(f"anchos: {widths}", file=sys.stderr)
    print(
        "duplicadas={duplicates} tautologicas={tautologies} vacias={empty_clauses}".format(
            **summary
        ),
        file=sys.stderr,
    )
    if summary["model"] is not None:
        print(
            f"modelo plantado: {summary['model']} "
            f"(satisface: {'si' if summary['model_satisfies'] else 'no'})",
            file=sys.stderr,
        )
    print(
        f"bytes={summary['bytes']} sha256={summary['sha256']}",
        file=sys.stderr,
    )


def parse_dimacs_text(text: str) -> tuple[int, int, list[tuple[int, ...]]]:
    """Parser DIMACS minimo para el selftest del generador."""
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith("c")
    ]
    if not lines:
        raise GenerationError("DIMACS sin cabecera")
    header = lines[0].split()
    if len(header) != 4 or header[0] != "p" or header[1] != "cnf":
        raise GenerationError("cabecera DIMACS invalida")
    n = int(header[2])
    m = int(header[3])
    clauses: list[tuple[int, ...]] = []
    current: list[int] = []
    for line in lines[1:]:
        for token in line.split():
            lit = int(token)
            if lit == 0:
                clauses.append(tuple(current))
                current = []
            else:
                if abs(lit) > n:
                    raise GenerationError(f"literal {lit} fuera de 1..{n}")
                current.append(lit)
    if current:
        raise GenerationError("clausula sin terminador 0")
    if len(clauses) != m:
        raise GenerationError(f"cabecera declara m={m}, hay {len(clauses)} clausulas")
    return n, m, clauses


def selftest_basic() -> None:
    instance = generate_instance(n=10, m=30, width_min=3, width_max=3, seed=1)
    assert instance.m == 30
    for clause in instance.clauses:
        assert len(clause) == 3
        assert len({abs(lit) for lit in clause}) == 3
        assert all(1 <= abs(lit) <= 10 for lit in clause)
    text = render_dimacs(instance)
    n, m, clauses = parse_dimacs_text(text)
    assert n == 10 and m == 30 and len(clauses) == 30
    assert clauses == instance.clauses


def selftest_deterministic() -> None:
    first = generate_instance(n=9, m=27, width_min=2, width_max=4, seed=1234)
    second = generate_instance(n=9, m=27, width_min=2, width_max=4, seed=1234)
    assert first.clauses == second.clauses
    assert render_dimacs(first) == render_dimacs(second)


def selftest_variable_width() -> None:
    instance = generate_instance(n=8, m=40, width_min=1, width_max=4, seed=2)
    assert all(1 <= len(clause) <= 4 for clause in instance.clauses)
    assert {len(clause) for clause in instance.clauses} <= {1, 2, 3, 4}


def selftest_planted() -> None:
    instance = generate_instance(
        n=8, m=25, width_min=3, width_max=3, seed=7, planted=True
    )
    assert instance.model is not None
    assert len(instance.model) == 8
    assert model_satisfies(instance.clauses, instance.model)
    explicit = generate_instance(
        n=8,
        m=25,
        width_min=3,
        width_max=3,
        seed=7,
        model="01010101",
    )
    assert explicit.model == "01010101"
    assert model_satisfies(explicit.clauses, explicit.model)


def selftest_unique() -> None:
    instance = generate_instance(
        n=6, m=20, width_min=2, width_max=2, seed=3, unique=True
    )
    keys = [canonical_clause(clause) for clause in instance.clauses]
    assert len(keys) == 20
    assert len(set(keys)) == 20


def selftest_forced() -> None:
    instance = generate_instance(
        n=4,
        m=12,
        width_min=2,
        width_max=2,
        seed=5,
        with_tautology=True,
        with_empty_clause=True,
    )
    assert instance.m == 12
    assert sum(1 for clause in instance.clauses if is_tautology(clause)) == 1
    assert sum(1 for clause in instance.clauses if not clause) == 1
    n, m, clauses = parse_dimacs_text(render_dimacs(instance))
    assert n == 4 and m == 12 and len(clauses) == 12


def selftest_zero_variables() -> None:
    instance = generate_instance(n=0, m=3, width_min=0, width_max=0, seed=0)
    assert instance.clauses == [(), (), ()]
    text = render_dimacs(instance)
    assert "p cnf 0 3" in text
    assert parse_dimacs_text(text) == (0, 3, [(), (), ()])
    empty = generate_instance(n=0, m=0, width_min=0, width_max=0, seed=0)
    assert empty.clauses == []
    assert "p cnf 0 0" in render_dimacs(empty)


def selftest_errors() -> None:
    bad_cases = [
        dict(n=3, m=1, width_min=4, width_max=4, seed=0),
        dict(n=-1, m=1, width_min=0, width_max=0, seed=0),
        dict(n=3, m=-1, width_min=1, width_max=1, seed=0),
        dict(n=3, m=1, width_min=0, width_max=0, seed=0, planted=True),
        dict(
            n=3,
            m=1,
            width_min=2,
            width_max=2,
            seed=0,
            planted=True,
            with_empty_clause=True,
        ),
        dict(
            n=3,
            m=1,
            width_min=2,
            width_max=2,
            seed=0,
            model="01",
        ),
        dict(n=2, m=5, width_min=2, width_max=2, seed=0, unique=True),
        dict(
            n=2,
            m=0,
            width_min=1,
            width_max=1,
            seed=0,
            with_empty_clause=True,
        ),
    ]
    for case in bad_cases:
        try:
            generate_instance(**case)
        except GenerationError:
            continue
        raise AssertionError(f"se esperaba GenerationError para {case}")


def run_selftest() -> dict:
    cases = [
        ("DIMACS basico", selftest_basic),
        ("reproducibilidad con semilla", selftest_deterministic),
        ("ancho variable", selftest_variable_width),
        ("modelo plantado", selftest_planted),
        ("clausulas unicas", selftest_unique),
        ("clausulas forzadas", selftest_forced),
        ("n=0", selftest_zero_variables),
        ("parametros invalidos", selftest_errors),
    ]
    results = []
    for name, test in cases:
        try:
            test()
        except Exception as exc:
            results.append(
                {
                    "name": name,
                    "ok": False,
                    "detail": f"{type(exc).__name__}: {exc}",
                }
            )
        else:
            results.append({"name": name, "ok": True, "detail": ""})
    return {
        "ok": all(item["ok"] for item in results),
        "cases": results,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Genera una instancia CNF aleatoria en DIMACS. "
            "Las clausulas usan variables distintas y signos aleatorios."
        )
    )
    parser.add_argument("--n", type=int, default=DEFAULT_N, help="numero de variables")
    parser.add_argument(
        "--m", type=int, default=DEFAULT_M, help="numero de clausulas (ocurrencias)"
    )
    parser.add_argument(
        "--width",
        type=int,
        default=DEFAULT_WIDTH,
        help=f"ancho minimo de clausula (por defecto {DEFAULT_WIDTH})",
    )
    parser.add_argument(
        "--width-max",
        type=int,
        default=None,
        help="ancho maximo; si se omite, todas las clausulas usan --width",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="semilla entera; si se omite, se usa una semilla aleatoria de 64 bits",
    )
    parser.add_argument(
        "--planted-model",
        action="store_true",
        help="genera una instancia satisfacible con un modelo plantado",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="modelo binario de longitud n; implica --planted-model",
    )
    parser.add_argument(
        "--unique",
        action="store_true",
        help="evita clausulas duplicadas",
    )
    parser.add_argument(
        "--with-tautology",
        action="store_true",
        help="anade una clausula tautologica forzada",
    )
    parser.add_argument(
        "--with-empty-clause",
        action="store_true",
        help="anade una clausula vacia forzada (instancia insatisfacible)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="fichero de salida; por defecto escribe en stdout",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="resumen de la instancia por stderr",
    )
    parser.add_argument("--selftest", action="store_true", help="ejecuta casos de prueba")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.selftest:
        result = run_selftest()
        for item in result["cases"]:
            state = "OK" if item["ok"] else "FALLO"
            detail = f" ({item['detail']})" if item["detail"] else ""
            print(f"[{state}] {item['name']}{detail}")
        total = len(result["cases"])
        passed = sum(1 for item in result["cases"] if item["ok"])
        print(f"selftest: {passed}/{total} casos OK")
        return 0 if result["ok"] else 1

    try:
        instance = generate_instance(
            n=args.n,
            m=args.m,
            width_min=args.width,
            width_max=args.width_max,
            seed=args.seed,
            planted=args.planted_model,
            model=args.model,
            unique=args.unique,
            with_tautology=args.with_tautology,
            with_empty_clause=args.with_empty_clause,
        )
    except GenerationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    text = render_dimacs(instance)
    if args.output is None or str(args.output) == "-":
        sys.stdout.write(text)
        destination = "<stdout>"
    else:
        try:
            args.output.write_text(text, encoding="utf-8")
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        destination = str(args.output)

    if args.stats:
        print_summary(instance_summary(instance, text), destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
