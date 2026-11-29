#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Oscar Riveros. All rights reserved.
# This source code is proprietary. Unauthorized use, distribution, or
# modification is prohibited without explicit written permission from the
# copyright holder. See LICENSE.txt.
"""Representacion prima de una CNF: elevacion prima L.

Para una CNF F sobre n variables declaradas, con

    pos(a) = sum_{i=1}^{n} a_i 2^{n-i},

primos p_0=2, p_1=3, ... y P_n = prod_{k=0}^{2^n-1} p_k, el script construye

    N_F^+ = prod_{a en Fals(F)} p_pos(a)
    N_F^- = P_n / N_F^+ = prod_{a en Sat(F)} p_pos(a)
    M_F   = prod_{C en F} prod_{a en Fals(C)} p_pos(a)
          = prod_{k=0}^{2^n-1} p_k^{v_F(k)},

donde v_F(k) cuenta las ocurrencias de clausula que falsifica la asignacion a_k.
La factorizacion de N_F^+ enumera Fals(F); la de N_F^- enumera Sat(F); los
exponentes de M_F son el perfil v_F, del que se obtienen #SAT, MinUNSAT y el
optimo de MaxSAT no ponderado.

El objeto tiene 2^n posiciones. --max-vars es una cota de recursos de esta
implementacion, no una restriccion del metodo; se eleva de forma explicita.

Uso:
  python docs/riveros/cnf_prima.py instancia.cnf
  python docs/riveros/cnf_prima.py instancia.cnf --verify
  python docs/riveros/cnf_prima.py instancia.cnf --json
  python docs/riveros/cnf_prima.py instancia.cnf --full
  python docs/riveros/cnf_prima.py --selftest

Entrada: DIMACS CNF con cabecera 'p cnf n m'. n es el numero total de
variables declaradas, incluidas las que no aparecen en las clausulas.

En --json, N_F^+, N_F^-, M_F y P_n se emiten como cadenas decimales exactas
(no como numeros JSON), para evitar limites de precision o de conversion en
consumidores distintos de este script.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

SCHEMA = "ariadna-prima/v1"
DEFAULT_MAX_VARS = 16
DEFAULT_MAX_DIGITS = 4000


class ParseError(ValueError):
    pass


def first_primes(count: int) -> list[int]:
    """Devuelve p_0, ..., p_{count-1} (p_0=2)."""
    if count <= 0:
        return []
    if count < 6:
        limit = 15
    else:
        log_count = math.log(count)
        limit = int(count * (log_count + math.log(log_count))) + 16
    while True:
        sieve = bytearray(b"\x01") * (limit + 1)
        sieve[0] = 0
        sieve[1] = 0
        for p in range(2, math.isqrt(limit) + 1):
            if sieve[p]:
                start = p * p
                sieve[start::p] = b"\x00" * (((limit - start) // p) + 1)
        primes = [i for i in range(2, limit + 1) if sieve[i]]
        if len(primes) >= count:
            return primes[:count]
        limit *= 2


def parse_dimacs(text: str, origin: str = "<entrada>") -> tuple[int, list[list[int]], int | None]:
    """Lee DIMACS CNF. Devuelve (n, clausulas, m_declarado)."""
    n: int | None = None
    declared_m: int | None = None
    clauses: list[list[int]] = []
    current: list[int] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("c"):
            continue
        if line.startswith("%"):
            break
        if line.startswith("p"):
            parts = line.split()
            if len(parts) != 4 or parts[1].lower() != "cnf":
                raise ParseError(f"{origin}:{lineno}: se esperaba 'p cnf n m'")
            if n is not None:
                raise ParseError(f"{origin}:{lineno}: cabecera 'p cnf' repetida")
            try:
                n = int(parts[2])
                declared_m = int(parts[3])
            except ValueError as exc:
                raise ParseError(f"{origin}:{lineno}: enteros invalidos en la cabecera") from exc
            if n < 0 or declared_m < 0:
                raise ParseError(f"{origin}:{lineno}: n y m deben ser no negativos")
            continue
        if n is None:
            raise ParseError(
                f"{origin}:{lineno}: falta la cabecera 'p cnf n m' "
                "(n declara todas las variables, incluidas las ausentes)"
            )
        for token in line.split():
            if token.startswith("%"):
                break
            try:
                lit = int(token)
            except ValueError as exc:
                raise ParseError(f"{origin}:{lineno}: literal invalido {token!r}") from exc
            if lit == 0:
                clauses.append(current)
                current = []
            else:
                if abs(lit) > n:
                    raise ParseError(
                        f"{origin}:{lineno}: literal {lit} fuera de 1..{n}"
                    )
                current.append(lit)
    if n is None:
        raise ParseError(f"{origin}: falta la cabecera 'p cnf n m'")
    if current:
        raise ParseError(f"{origin}: la ultima clausula no termina en 0")
    return n, clauses, declared_m


def normalize_clause(lits: Iterable[int]) -> tuple[int, ...]:
    """Elimina literales repetidos del mismo signo; conserva signos opuestos."""
    return tuple(sorted(set(lits), key=lambda lit: (abs(lit), lit)))


def is_tautology(clause: Iterable[int]) -> bool:
    lits = set(clause)
    return any(-lit in lits for lit in lits)


def assignment_string(k: int, n: int) -> str:
    if n == 0:
        return ""
    return format(k, f"0{n}b")


def clause_subcube(clause: Iterable[int], n: int) -> tuple[int, int]:
    """Subcubo (base, libres) de indices de asignacion que falsifican la clausula."""
    base = 0
    present = 0
    for lit in clause:
        bit = 1 << (n - abs(lit))
        present |= bit
        if lit < 0:
            base |= bit
    free = ((1 << n) - 1) ^ present
    return base, free


def iter_subcube_positions(base: int, free: int) -> Iterator[int]:
    sub = free
    while True:
        yield base | sub
        if sub == 0:
            return
        sub = (sub - 1) & free


def clause_value(clause: Iterable[int], k: int, n: int) -> bool:
    for lit in clause:
        bit = (k >> (n - abs(lit))) & 1
        if (lit > 0 and bit == 1) or (lit < 0 and bit == 0):
            return True
    return False


def eval_formula(clauses: Iterable[Iterable[int]], k: int, n: int) -> bool:
    return all(clause_value(clause, k, n) for clause in clauses)


def direct_scan(n: int, clauses: Iterable[Iterable[int]]) -> tuple[bytearray, list[int]]:
    """Evalua F asignacion por asignacion, sin usar las mascaras."""
    size = 1 << n
    fals = bytearray(size)
    profile = [0] * size
    clause_list = list(clauses)
    for k in range(size):
        for clause in clause_list:
            if not clause_value(clause, k, n):
                fals[k] = 1
                profile[k] += 1
    return fals, profile


def product_tree(values: Iterable[int]) -> int:
    items = list(values)
    if not items:
        return 1
    while len(items) > 1:
        nxt: list[int] = []
        for i in range(0, len(items) - 1, 2):
            nxt.append(items[i] * items[i + 1])
        if len(items) % 2:
            nxt.append(items[-1])
        items = nxt
    return items[0]


def pack_bits(bits: bytearray) -> bytes:
    buf = bytearray((len(bits) + 7) // 8)
    for k, value in enumerate(bits):
        if value:
            buf[k >> 3] |= 1 << (k & 7)
    return bytes(buf)


def pack_mask(bits: bytearray) -> int:
    return int.from_bytes(pack_bits(bits), "little")


@dataclass
class Analysis:
    n: int
    m: int
    declared_m: int | None
    clauses: list[tuple[int, ...]]
    size: int
    primes: list[int]
    fals: bytearray
    profile: list[int]
    s_mask: int
    n_plus: int
    n_minus: int
    p_n: int
    m_f: int
    fals_positions: list[int]
    sat_positions: list[int]
    distribution: dict[int, int]
    tautologies: int
    empty_clauses: int

    @property
    def num_sat(self) -> int:
        return len(self.sat_positions)

    @property
    def min_unsat(self) -> int:
        return min(self.profile)

    @property
    def maxsat_opt(self) -> int:
        return self.m - self.min_unsat


def build_analysis(
    n: int,
    clauses: Iterable[Iterable[int]],
    declared_m: int | None = None,
    max_vars: int = DEFAULT_MAX_VARS,
) -> Analysis:
    if n < 0:
        raise ParseError("n debe ser no negativo")
    if n > max_vars:
        raise ParseError(
            f"n={n} excede --max-vars={max_vars}; el objeto tiene 2^n posiciones. "
            "Eleve la cota de recursos de forma explicita con --max-vars."
        )

    normalized: list[tuple[int, ...]] = []
    for clause in clauses:
        norm = normalize_clause(clause)
        for lit in norm:
            if not 1 <= abs(lit) <= n:
                raise ParseError(f"literal {lit} fuera de 1..{n}")
        normalized.append(norm)

    size = 1 << n
    primes = first_primes(size)
    fals = bytearray(size)
    profile = [0] * size
    tautologies = 0
    empty_clauses = 0

    for clause in normalized:
        if is_tautology(clause):
            tautologies += 1
            continue
        if not clause:
            empty_clauses += 1
        base, free = clause_subcube(clause, n)
        for position in iter_subcube_positions(base, free):
            fals[position] = 1
            profile[position] += 1

    fals_positions = [k for k in range(size) if fals[k]]
    sat_positions = [k for k in range(size) if not fals[k]]
    distribution: dict[int, int] = {}
    for value in profile:
        distribution[value] = distribution.get(value, 0) + 1

    n_plus = product_tree(primes[k] for k in fals_positions)
    n_minus = product_tree(primes[k] for k in sat_positions)
    p_n = product_tree(primes)
    m_f = product_tree(
        primes[k] ** profile[k] for k in range(size) if profile[k] > 0
    )

    return Analysis(
        n=n,
        m=len(normalized),
        declared_m=declared_m,
        clauses=normalized,
        size=size,
        primes=primes,
        fals=fals,
        profile=profile,
        s_mask=pack_mask(fals),
        n_plus=n_plus,
        n_minus=n_minus,
        p_n=p_n,
        m_f=m_f,
        fals_positions=fals_positions,
        sat_positions=sat_positions,
        distribution=distribution,
        tautologies=tautologies,
        empty_clauses=empty_clauses,
    )


def support_from_factorization(
    primes: list[int], factors: Iterable[tuple[int, int]]
) -> list[int]:
    """Reconstruye los indices k del soporte a partir de FACT(N) y el universo."""
    index = {prime: k for k, prime in enumerate(primes)}
    support: list[int] = []
    for prime, exponent in factors:
        if exponent <= 0 or prime not in index:
            raise ValueError(f"factor {prime}^{exponent} fuera del universo")
        support.append(index[prime])
    return sorted(support)


def decode_witness(n: int, falsifying_support: Iterable[int]) -> int | None:
    """Decodificador de Algorithm 1: solo recibe n y el soporte de N_F^+."""
    present = set(falsifying_support)
    for k in range(1 << n):
        if k not in present:
            return k
    return None


def verify_analysis(analysis: Analysis) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    fals_direct, profile_direct = direct_scan(analysis.n, analysis.clauses)
    check("S_F coincide con la evaluacion directa de F", analysis.fals == fals_direct)
    check("v_F coincide con la evaluacion directa", analysis.profile == profile_direct)
    check("S_F empaquetado coincide con la mascara", pack_mask(analysis.fals) == analysis.s_mask)

    n_plus = product_tree(analysis.primes[k] for k in analysis.fals_positions)
    n_minus = product_tree(analysis.primes[k] for k in analysis.sat_positions)
    p_n = product_tree(analysis.primes)
    check("N_F^+ reconstruido desde su soporte", n_plus == analysis.n_plus)
    check("N_F^- reconstruido desde su soporte", n_minus == analysis.n_minus)
    check("P_n coincide con el producto del universo", p_n == analysis.p_n)
    check("N_F^+ * N_F^- = P_n", analysis.n_plus * analysis.n_minus == analysis.p_n)

    radical = product_tree(
        analysis.primes[k] for k in range(analysis.size) if analysis.profile[k] > 0
    )
    check("rad(M_F) = N_F^+", radical == analysis.n_plus)

    per_clause: list[int] = []
    for clause in analysis.clauses:
        if is_tautology(clause):
            continue
        base, free = clause_subcube(clause, analysis.n)
        per_clause.append(
            product_tree(
                analysis.primes[position]
                for position in iter_subcube_positions(base, free)
            )
        )
    check("M_F = producto de los N_{F,C}", product_tree(per_clause) == analysis.m_f)
    check(
        "P_n | M_F si y solo si F es insatisfacible",
        (analysis.m_f % analysis.p_n == 0) == (analysis.num_sat == 0),
    )
    check(
        "#SAT = omega(N_F^-) = D_F(0)",
        analysis.num_sat == len(analysis.sat_positions) == analysis.distribution.get(0, 0),
    )
    check("MinUNSAT = min_k v_F(k)", analysis.min_unsat == min(analysis.profile))

    plus_factors = [(analysis.primes[k], 1) for k in analysis.fals_positions]
    minus_factors = [(analysis.primes[k], 1) for k in analysis.sat_positions]
    try:
        plus_support = support_from_factorization(analysis.primes, plus_factors)
        minus_support = support_from_factorization(analysis.primes, minus_factors)
        factors_ok = True
    except ValueError:
        plus_support = []
        minus_support = []
        factors_ok = False
    check("los factores de N_F^+ y N_F^- pertenecen al universo", factors_ok)
    check(
        "el soporte de FACT(N_F^+) coincide con Fals(F)",
        plus_support == analysis.fals_positions,
    )
    check(
        "el soporte de FACT(N_F^-) coincide con Sat(F)",
        minus_support == analysis.sat_positions,
    )

    witness = decode_witness(analysis.n, plus_support)
    if analysis.sat_positions:
        ok = witness is not None and eval_formula(
            analysis.clauses, witness, analysis.n
        )
        check("el decodificador produce un modelo verificado", ok)
    else:
        check("el decodificador produce UNSAT", witness is None)

    return {"ok": all(item["ok"] for item in checks), "checks": checks}


def digest_int(value: int) -> str:
    if value == 0:
        data = b""
    else:
        data = value.to_bytes((value.bit_length() + 7) // 8, "big")
    return "sha256:" + hashlib.sha256(data).hexdigest()


def format_int(value: int, full: bool, max_digits: int) -> str:
    if value == 0:
        return "0"
    if not full and value.bit_length() > (max_digits * 332193) // 100000 + 8:
        return f"<{value.bit_length()} bits, {digest_int(value)}>"
    text = str(value)
    if not full and len(text) > max_digits:
        return f"<{len(text)} digitos, {digest_int(value)}>"
    return text


def abbreviate(items: list[str], full: bool, limit: int = 24) -> str:
    if full or len(items) <= limit:
        return ", ".join(items)
    half = max(1, limit // 2)
    return ", ".join(items[:half] + [f"... ({len(items)} en total) ..."] + items[-half:])


def format_factors(factors: Iterable[tuple[int, int]], full: bool) -> str:
    items = [f"({prime}, {exponent})" for prime, exponent in factors]
    if not items:
        return "[]"
    return "[" + abbreviate(items, full) + "]"


def format_indices(indices: Iterable[int], full: bool) -> str:
    items = [f"p_{k}" for k in indices]
    if not items:
        return "vacio"
    return abbreviate(items, full)


def format_mask(analysis: Analysis, full: bool) -> str:
    text = format(analysis.s_mask, "x")
    if len(text) % 2:
        text = "0" + text
    if full or len(text) <= 4096:
        return "0x" + text
    digest = hashlib.sha256(
        analysis.s_mask.to_bytes((analysis.size + 7) // 8, "little")
    ).hexdigest()
    return (
        f"0x{text[:64]}...{text[-64:]} "
        f"({analysis.size} bits, sha256:{digest})"
    )


def format_models(analysis: Analysis, full: bool, limit: int = 4096) -> str:
    size = analysis.size
    if full or size <= limit:
        return "".join("0" if bit else "1" for bit in analysis.fals)
    models_mask = ((1 << size) - 1) ^ analysis.s_mask
    digest = hashlib.sha256(
        models_mask.to_bytes((size + 7) // 8, "little")
    ).hexdigest()
    prefix = "".join("0" if analysis.fals[k] else "1" for k in range(64))
    suffix = "".join("0" if analysis.fals[k] else "1" for k in range(size - 64, size))
    return f"{prefix}...{suffix} ({size} bits, sha256:{digest})"


def format_profile(profile: list[int], full: bool, limit: int = 96) -> str:
    if full or len(profile) <= limit:
        return "[" + ", ".join(str(v) for v in profile) + "]"
    half = max(1, limit // 2)
    head = ", ".join(str(v) for v in profile[:half])
    tail = ", ".join(str(v) for v in profile[-half:])
    return f"[{head}, ... ({len(profile)} posiciones) ..., {tail}]"


def format_distribution(distribution: dict[int, int], full: bool) -> str:
    items = [f"D_F({value})={count}" for value, count in sorted(distribution.items())]
    return abbreviate(items, full)


def format_report(
    analysis: Analysis,
    full: bool,
    max_digits: int,
    verification: dict[str, Any] | None = None,
) -> str:
    lines: list[str] = []
    header = f"instancia: n={analysis.n}, m={analysis.m}"
    extras: list[str] = []
    if analysis.tautologies:
        extras.append(f"tautologicas={analysis.tautologies}")
    if analysis.empty_clauses:
        extras.append(f"vacias={analysis.empty_clauses}")
    if extras:
        header += " (" + ", ".join(extras) + ")"
    lines.append(header)
    if analysis.declared_m is not None and analysis.declared_m != analysis.m:
        lines.append(
            f"aviso: la cabecera declara m={analysis.declared_m}; "
            f"ocurrencias leidas={analysis.m}"
        )
    lines.append(
        f"universo: {analysis.size} primos p_0..p_{analysis.size - 1}; "
        f"P_{analysis.n} = {format_int(analysis.p_n, full, max_digits)}"
    )
    lines.append("")
    lines.append(
        f"S_F (1=falsificante) = {format_mask(analysis, full)} "
        f"({len(analysis.fals_positions)} de {analysis.size} bits a 1)"
    )
    lines.append(f"N_F^+ = {format_int(analysis.n_plus, full, max_digits)}")
    lines.append(
        "  FACT(N_F^+) = "
        + format_factors(
            ((analysis.primes[k], 1) for k in analysis.fals_positions), full
        )
    )
    lines.append(f"  indices: {format_indices(analysis.fals_positions, full)}")
    lines.append(f"N_F^- = {format_int(analysis.n_minus, full, max_digits)}")
    lines.append(
        "  FACT(N_F^-) = "
        + format_factors(
            ((analysis.primes[k], 1) for k in analysis.sat_positions), full
        )
    )
    lines.append(f"  indices: {format_indices(analysis.sat_positions, full)}")
    lines.append(f"M_F = {format_int(analysis.m_f, full, max_digits)}")
    lines.append(
        "  exponentes: "
        + format_factors(
            (
                (analysis.primes[k], analysis.profile[k])
                for k in range(analysis.size)
                if analysis.profile[k] > 0
            ),
            full,
        )
    )
    lines.append("")
    lines.append(f"perfil v_F = {format_profile(analysis.profile, full)}")
    lines.append(f"distribucion: {format_distribution(analysis.distribution, full)}")
    lines.append(
        f"#SAT = omega(N_F^-) = 2^{analysis.n} - omega(N_F^+) = "
        f"{analysis.num_sat}"
    )
    mu = 1 if analysis.num_sat % 2 == 0 else -1
    lines.append(f"tau(N_F^-) = 2^#SAT = 2^{analysis.num_sat}")
    lines.append(f"mu(N_F^-) = (-1)^#SAT = {mu}")
    lines.append(f"MinUNSAT = min_k v_F(k) = {analysis.min_unsat}")
    lines.append(f"OPT_MaxSAT = m - MinUNSAT = {analysis.maxsat_opt}")
    lines.append(
        f"modelos (k=0..{analysis.size - 1}; 1=modelo): "
        f"{format_models(analysis, full)}"
    )
    if analysis.sat_positions:
        witness = analysis.sat_positions[0]
        assignment = assignment_string(witness, analysis.n)
        ok = eval_formula(analysis.clauses, witness, analysis.n)
        shown = assignment if assignment else "()"
        lines.append(
            f"testigo: k={witness}, a={shown}, "
            f"F(a)={'1' if ok else '0'}"
        )
    else:
        lines.append("testigo: ninguno (F es insatisfacible)")

    if verification is not None:
        lines.append("")
        lines.append("verificacion independiente:")
        for item in verification["checks"]:
            mark = "OK" if item["ok"] else "FALLO"
            detail = f": {item['detail']}" if item.get("detail") else ""
            lines.append(f"  [{mark}] {item['name']}{detail}")
        lines.append(f"  resultado: {'OK' if verification['ok'] else 'FALLO'}")
    return "\n".join(lines)


def canonical_dimacs(n: int, clauses: Iterable[Iterable[int]]) -> str:
    normalized = [normalize_clause(clause) for clause in clauses]
    normalized.sort()
    lines = [f"p cnf {n} {len(normalized)}"]
    for clause in normalized:
        if clause:
            lines.append(" ".join(str(lit) for lit in clause) + " 0")
        else:
            lines.append("0")
    return "\n".join(lines) + "\n"


def cnf_sha256(n: int, clauses: Iterable[Iterable[int]]) -> str:
    data = canonical_dimacs(n, clauses).encode("utf-8")
    return "sha256:" + hashlib.sha256(data).hexdigest()


def witness_json(analysis: Analysis) -> dict[str, Any] | None:
    if not analysis.sat_positions:
        return None
    witness = analysis.sat_positions[0]
    return {
        "k": witness,
        "assignment": assignment_string(witness, analysis.n),
        "satisfies": eval_formula(analysis.clauses, witness, analysis.n),
    }


def analysis_json(
    analysis: Analysis, verification: dict[str, Any] | None = None
) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "n": analysis.n,
        "m": analysis.m,
        "declared_m": analysis.declared_m,
        "tautologies": analysis.tautologies,
        "empty_clauses": analysis.empty_clauses,
        "cnf_sha256": cnf_sha256(analysis.n, analysis.clauses),
        "size": analysis.size,
        "integer_encoding": "decimal string",
        "primes": analysis.primes,
        "s_f_hex": hex(analysis.s_mask),
        "s_f_ones": len(analysis.fals_positions),
        "n_plus": str(analysis.n_plus),
        "n_minus": str(analysis.n_minus),
        "p_n": str(analysis.p_n),
        "m_f": str(analysis.m_f),
        "num_sat": analysis.num_sat,
        "omega_n_plus": len(analysis.fals_positions),
        "omega_n_minus": len(analysis.sat_positions),
        "mu_n_minus": 1 if analysis.num_sat % 2 == 0 else -1,
        "min_unsat": analysis.min_unsat,
        "maxsat_opt": analysis.maxsat_opt,
        "distribution": {str(value): count for value, count in sorted(analysis.distribution.items())},
        "violation_profile": analysis.profile,
        "falsifying_positions": analysis.fals_positions,
        "satisfying_positions": analysis.sat_positions,
        "factorization_n_plus": [
            [analysis.primes[k], 1] for k in analysis.fals_positions
        ],
        "factorization_n_minus": [
            [analysis.primes[k], 1] for k in analysis.sat_positions
        ],
        "factorization_m_f": [
            [analysis.primes[k], analysis.profile[k]]
            for k in range(analysis.size)
            if analysis.profile[k] > 0
        ],
        "witness": witness_json(analysis),
        "verification": verification,
    }


def selftest_cases() -> list[tuple[str, int, list[list[int]], dict[str, Any]]]:
    return [
        (
            "ejemplo del articulo",
            3,
            [[1, -2], [-1, 2, 3]],
            {
                "m": 2,
                "s_mask": 28,
                "n_plus": 385,
                "n_minus": 25194,
                "p_n": 9699690,
                "m_f": 385,
                "profile": [0, 0, 1, 1, 1, 0, 0, 0],
                "num_sat": 5,
                "min_unsat": 0,
                "maxsat_opt": 2,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
        (
            "n=1 sin clausulas",
            1,
            [],
            {
                "m": 0,
                "s_mask": 0,
                "n_plus": 1,
                "n_minus": 6,
                "p_n": 6,
                "m_f": 1,
                "profile": [0, 0],
                "num_sat": 2,
                "min_unsat": 0,
                "maxsat_opt": 0,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
        (
            "clausula duplicada",
            1,
            [[1], [1]],
            {
                "m": 2,
                "s_mask": 1,
                "n_plus": 2,
                "n_minus": 3,
                "p_n": 6,
                "m_f": 4,
                "profile": [2, 0],
                "num_sat": 1,
                "min_unsat": 0,
                "maxsat_opt": 2,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
        (
            "contradiccion n=1",
            1,
            [[1], [-1]],
            {
                "m": 2,
                "s_mask": 3,
                "n_plus": 6,
                "n_minus": 1,
                "p_n": 6,
                "m_f": 6,
                "profile": [1, 1],
                "num_sat": 0,
                "min_unsat": 1,
                "maxsat_opt": 1,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
        (
            "tautologia contada en m",
            1,
            [[1], [1, -1]],
            {
                "m": 2,
                "s_mask": 1,
                "n_plus": 2,
                "n_minus": 3,
                "p_n": 6,
                "m_f": 2,
                "profile": [1, 0],
                "num_sat": 1,
                "min_unsat": 0,
                "maxsat_opt": 2,
                "tautologies": 1,
                "empty_clauses": 0,
            },
        ),
        (
            "clausula vacia n=1",
            1,
            [[]],
            {
                "m": 1,
                "s_mask": 3,
                "n_plus": 6,
                "n_minus": 1,
                "p_n": 6,
                "m_f": 6,
                "profile": [1, 1],
                "num_sat": 0,
                "min_unsat": 1,
                "maxsat_opt": 0,
                "tautologies": 0,
                "empty_clauses": 1,
            },
        ),
        (
            "n=0 sin clausulas",
            0,
            [],
            {
                "m": 0,
                "s_mask": 0,
                "n_plus": 1,
                "n_minus": 2,
                "p_n": 2,
                "m_f": 1,
                "profile": [0],
                "num_sat": 1,
                "min_unsat": 0,
                "maxsat_opt": 0,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
        (
            "n=0 clausula vacia",
            0,
            [[]],
            {
                "m": 1,
                "s_mask": 1,
                "n_plus": 2,
                "n_minus": 1,
                "p_n": 2,
                "m_f": 2,
                "profile": [1],
                "num_sat": 0,
                "min_unsat": 1,
                "maxsat_opt": 0,
                "tautologies": 0,
                "empty_clauses": 1,
            },
        ),
        (
            "clausulas con interseccion",
            2,
            [[1], [2]],
            {
                "m": 2,
                "s_mask": 7,
                "n_plus": 30,
                "n_minus": 7,
                "p_n": 210,
                "m_f": 60,
                "profile": [2, 1, 1, 0],
                "num_sat": 1,
                "min_unsat": 0,
                "maxsat_opt": 2,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
        (
            "variable declarada ausente",
            2,
            [[1]],
            {
                "m": 1,
                "s_mask": 3,
                "n_plus": 6,
                "n_minus": 35,
                "p_n": 210,
                "m_f": 6,
                "profile": [1, 1, 0, 0],
                "num_sat": 2,
                "min_unsat": 0,
                "maxsat_opt": 1,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
        (
            "literal repetido en la clausula",
            1,
            [[1, 1]],
            {
                "m": 1,
                "s_mask": 1,
                "n_plus": 2,
                "n_minus": 3,
                "p_n": 6,
                "m_f": 2,
                "profile": [1, 0],
                "num_sat": 1,
                "min_unsat": 0,
                "maxsat_opt": 1,
                "tautologies": 0,
                "empty_clauses": 0,
            },
        ),
    ]


def run_selftest() -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    for name, n, clauses, expected in selftest_cases():
        analysis = build_analysis(n, clauses, declared_m=len(clauses), max_vars=8)
        verification = verify_analysis(analysis)
        actual = {
            "m": analysis.m,
            "s_mask": analysis.s_mask,
            "n_plus": analysis.n_plus,
            "n_minus": analysis.n_minus,
            "p_n": analysis.p_n,
            "m_f": analysis.m_f,
            "profile": analysis.profile,
            "num_sat": analysis.num_sat,
            "min_unsat": analysis.min_unsat,
            "maxsat_opt": analysis.maxsat_opt,
            "tautologies": analysis.tautologies,
            "empty_clauses": analysis.empty_clauses,
        }
        failed = [key for key in expected if actual[key] != expected[key]]
        if not verification["ok"]:
            failed.append("verificacion")
        results.append({"name": name, "ok": not failed, "failed": failed})
    return {
        "ok": all(item["ok"] for item in results),
        "cases": results,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Convierte una CNF (DIMACS) en su representacion prima: "
            "N_F^+, N_F^-, M_F, perfil de violaciones, #SAT y MaxSAT."
        )
    )
    parser.add_argument("cnf", nargs="?", help="fichero DIMACS; '-' lee stdin")
    parser.add_argument("--json", action="store_true", help="salida JSON completa")
    parser.add_argument(
        "--verify",
        action="store_true",
        help="verificacion independiente por evaluacion directa y decodificador",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="no truncar enteros, listas ni vectores en la salida de texto",
    )
    parser.add_argument(
        "--max-vars",
        type=int,
        default=DEFAULT_MAX_VARS,
        help=f"cota de recursos 2^n (por defecto {DEFAULT_MAX_VARS})",
    )
    parser.add_argument(
        "--max-digits",
        type=int,
        default=DEFAULT_MAX_DIGITS,
        help=f"digitos maximos antes de resumir un entero (por defecto {DEFAULT_MAX_DIGITS})",
    )
    parser.add_argument("--selftest", action="store_true", help="ejecuta casos de prueba")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_vars < 0:
        parser.error("--max-vars debe ser no negativo")
    if args.max_digits < 1:
        parser.error("--max-digits debe ser positivo")

    if args.selftest:
        result = run_selftest()
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        else:
            for item in result["cases"]:
                state = "OK" if item["ok"] else "FALLO"
                detail = "" if item["ok"] else f" ({', '.join(item['failed'])})"
                print(f"[{state}] {item['name']}{detail}")
            total = len(result["cases"])
            passed = sum(1 for item in result["cases"] if item["ok"])
            print(f"selftest: {passed}/{total} casos OK")
        return 0 if result["ok"] else 1

    if not args.cnf:
        parser.error("se requiere un fichero DIMACS o --selftest")

    try:
        if args.cnf == "-":
            text = sys.stdin.read()
            origin = "<stdin>"
        else:
            text = Path(args.cnf).read_text(encoding="utf-8")
            origin = args.cnf
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    try:
        n, clauses, declared_m = parse_dimacs(text, origin)
        analysis = build_analysis(
            n,
            clauses,
            declared_m=declared_m,
            max_vars=args.max_vars,
        )
    except ParseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    verification = verify_analysis(analysis) if args.verify else None

    if args.json:
        print(
            json.dumps(
                analysis_json(analysis, verification),
                ensure_ascii=False,
            )
        )
    else:
        print(
            format_report(
                analysis,
                full=args.full,
                max_digits=args.max_digits,
                verification=verification,
            )
        )

    if verification is not None and not verification["ok"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
