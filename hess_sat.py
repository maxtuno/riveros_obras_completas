#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (c) 2026 Oscar Riveros. All rights reserved.
# This source code is proprietary. Unauthorized use, distribution, or
# modification is prohibited without explicit written permission from the
# copyright holder. See LICENSE.txt.
"""HESS-SAT: referencia en Python, equivalente bit a bit a hess_sat.c.

Este fichero es el espejo en Python de ``hess_sat.c`` (ambos en la carpeta
principal del repositorio). No es una reimplementacion independiente: reproduce
la misma semantica, las mismas estructuras de datos (ocurrencias en formato
CSR, lista de clausulas insatisfechas con borrado por intercambio, cola
circular para el pulido CNF), el mismo generador pseudoaleatorio (splitmix64 +
xorshift64*) y el mismo orden de operaciones. En consecuencia, para la misma
instancia y las mismas opciones **sin presupuesto de reloj**, ambos programas
producen la misma secuencia de estados: mismo estado final, mismo numero de
pasos, mismo numero de reinicios usados, mismo modelo. Eso se comprueba en
``hess/equiv_test.py``. El banco de pruebas, los datos y las instrucciones
estan en la carpeta ``hess/`` (ver ``hess/README.md``); el articulo, en
``HESS.tex`` y ``HESS_EN.tex``.

Arquitectura (identica en C y en Python):

  * parser DIMACS 3-CNF estricto; las clausulas tautologicas se descartan y
    no cuentan en m; una clausula vacia o unidades contradictorias dan UNSAT
    trivial;
  * linealizacion de Fourier de MAX-3SAT a MAX-LIN2 con dos constantes fijas
    (pesos 2^(3-w) por clausula de ancho w): la puntuacion es 4 * sat(x);
  * umbral B = W - 4 * sum_C gamma_C; U(x) == B si y solo si la CNF se
    satisface (Teorema de la Seccion 4.6 del articulo);
  * motor HESS sobre MAX-LIN2 con movimientos de orden k y variantes
    classic / inf / inf-break;
  * pulido lineal (primera mejora);
  * evaluador incremental de la CNF y pulido CNF con cola FIFO;
  * reparacion WalkSAT con ruido 0.5;
  * portfolio de reinicios, todos con arranque uniforme (algoritmo RANDOM);
  * verificacion del modelo contra la CNF original antes de emitir SAT.

Contrato de salida: 10 = SAT (modelo verificado), 0 = UNKNOWN, 20 = UNSAT
trivial, 2 = error. UNKNOWN no afirma nada sobre la instancia.

Uso:
  python hess_sat.py instancia.cnf --restarts 2048 --seed 1 --orders 1 --stats
  python hess_sat.py --selftest
"""

from __future__ import annotations

import argparse
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Sequence

MASK64 = (1 << 64) - 1
INT64_MAX = (1 << 63) - 1

VAR_CLASSIC = 0
VAR_INF = 1
VAR_INF_BREAK = 2
VARIANT_CODE = {"classic": VAR_CLASSIC, "inf": VAR_INF, "inf-break": VAR_INF_BREAK}


class DimacsError(ValueError):
    """Error de formato DIMACS."""


# ---------------------------------------------------------------------------
# Generador pseudoaleatorio: splitmix64 (siembra) + xorshift64*
# ---------------------------------------------------------------------------


class Rng:
    """Replica exacta de ``Rng`` en hess_sat.c."""

    __slots__ = ("s",)

    def __init__(self, seed: int) -> None:
        z = (seed + 0x9E3779B97F4A7C15) & MASK64
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        z = (z ^ (z >> 31)) & MASK64
        self.s = z if z else 0x2545F4914F6CDD1D
        for _ in range(8):
            self.next()

    def next(self) -> int:
        x = self.s
        x ^= x >> 12
        x ^= (x << 25) & MASK64
        x ^= x >> 27
        self.s = x
        return (x * 2685821657736338717) & MASK64

    def u32(self) -> int:
        return self.next() >> 32

    def rand_int(self, bound: int) -> int:
        """Entero en [0, bound). Si bound <= 1 no consume estado."""
        return 0 if bound <= 1 else self.u32() % bound

    def bit(self) -> int:
        return (self.next() >> 63) & 1


# ---------------------------------------------------------------------------
# Instancia
# ---------------------------------------------------------------------------


@dataclass
class Instance:
    n: int = 0
    m: int = 0
    cl: list[list[int]] = field(default_factory=list)
    cw: list[int] = field(default_factory=list)
    tautologies: int = 0
    empty_clauses: int = 0
    trivial_unsat: bool = False
    unsat_reason: str | None = None
    # ocurrencias en la CNF (CSR)
    cocc_start: list[int] = field(default_factory=list)
    cocc_ci: list[int] = field(default_factory=list)
    cocc_pos: list[int] = field(default_factory=list)
    # linealizacion
    q: int = 0
    eq_len: list[int] = field(default_factory=list)
    eq_vars: list[int] = field(default_factory=list)  # 3 * q
    eq_rhs: list[int] = field(default_factory=list)
    eq_w: list[int] = field(default_factory=list)
    W: int = 0
    B: int = 0
    # ocurrencias en la linealizacion (CSR)
    occ_start: list[int] = field(default_factory=list)
    occ_eq: list[int] = field(default_factory=list)
    occ_w: list[int] = field(default_factory=list)


def parse_dimacs(text: str) -> Instance:
    """Parser DIMACS 3-CNF. Descarta tautologicas (no cuentan en m)."""
    n: int | None = None
    declared_m: int | None = None
    clauses: list[list[int]] = []
    taut = 0
    empty_cl = 0
    trivial = False
    reason: str | None = None
    units_pos: set[int] = set()
    units_neg: set[int] = set()
    current: list[int] = []
    header_done = False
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
            header_done = True
            continue
        if not header_done:
            raise DimacsError("clausula antes de la cabecera p cnf")
        for token in stripped.split():
            try:
                lit = int(token)
            except ValueError as exc:
                raise DimacsError(f"literal invalido: {token!r}") from exc
            if lit == 0:
                # depurar duplicados y detectar tautologia
                uniq: list[int] = []
                is_taut = False
                for x in current:
                    if x in uniq:
                        continue
                    if -x in uniq:
                        is_taut = True
                        break
                    uniq.append(x)
                current = []
                if is_taut:
                    taut += 1
                    continue
                if not uniq:
                    trivial = True
                    empty_cl += 1
                    reason = "clausula vacia"
                    continue
                if len(uniq) > 3:
                    raise DimacsError(
                        f"clausula de ancho {len(uniq)}: el parser es para 3-CNF"
                    )
                if len(uniq) == 1:
                    (units_pos if uniq[0] > 0 else units_neg).add(abs(uniq[0]))
                clauses.append(uniq)
            else:
                if abs(lit) > n:
                    raise DimacsError(f"literal {lit} fuera de 1..{n}")
                current.append(lit)
    if n is None:
        raise DimacsError("falta la cabecera p cnf")
    if current:
        raise DimacsError("la ultima clausula no termina en 0")
    total_clauses = len(clauses) + taut + empty_cl
    if declared_m != total_clauses:
        raise DimacsError(
            f"la cabecera declara m={declared_m} y hay {total_clauses} clausulas"
        )
    if not trivial and (units_pos & units_neg):
        trivial = True
        reason = "unidades contradictorias"
    inst = Instance(
        n=n,
        m=len(clauses),
        cl=clauses,
        cw=[len(c) for c in clauses],
        tautologies=taut,
        empty_clauses=empty_cl,
        trivial_unsat=trivial,
        unsat_reason=reason,
    )
    build_cnf_occ(inst)
    build_linear(inst)
    return inst


def parse_file(path: str | Path) -> Instance:
    return parse_dimacs(Path(path).read_text(encoding="utf-8-sig", errors="replace"))


def build_cnf_occ(inst: Instance) -> None:
    n = inst.n
    start = [0] * (n + 1)
    for lits in inst.cl:
        for lit in lits:
            start[abs(lit)] += 1
    for v in range(n):
        start[v + 1] += start[v]
    total = start[n]
    ci_arr = [0] * total
    pos_arr = [0] * total
    pos = start[:]
    for ci, lits in enumerate(inst.cl):
        for j, lit in enumerate(lits):
            v = abs(lit) - 1
            idx = pos[v]
            pos[v] = idx + 1
            ci_arr[idx] = ci
            pos_arr[idx] = j
    inst.cocc_start = start
    inst.cocc_ci = ci_arr
    inst.cocc_pos = pos_arr


def build_linear(inst: Instance) -> None:
    """Linealizacion de Fourier: cada clausula de ancho w da 2^w - 1
    ecuaciones de peso 2^(3-w)."""
    eq_len: list[int] = []
    eq_vars: list[int] = []
    eq_rhs: list[int] = []
    eq_w: list[int] = []
    W = 0
    for lits in inst.cl:
        w = len(lits)
        scale = 1 << (3 - w)
        for sz in range(1, w + 1):
            # subconjuntos en el mismo orden que el bucle C (indices crecientes)
            idx = list(range(sz))
            while True:
                rhs = 1
                eq_len.append(sz)
                for k in range(sz):
                    lit = lits[idx[k]]
                    eq_vars.append(abs(lit) - 1)
                    if lit < 0:
                        rhs ^= 1
                for _ in range(3 - sz):
                    eq_vars.append(0)  # ranura no usada
                eq_rhs.append(rhs)
                eq_w.append(scale)
                W += scale
                i = sz - 1
                while i >= 0 and idx[i] == w - sz + i:
                    i -= 1
                if i < 0:
                    break
                idx[i] += 1
                for j in range(i + 1, sz):
                    idx[j] = idx[j - 1] + 1
    inst.q = len(eq_w)
    inst.eq_len = eq_len
    inst.eq_vars = eq_vars
    inst.eq_rhs = eq_rhs
    inst.eq_w = eq_w
    inst.W = W
    inst.B = W - 4 * inst.m
    n = inst.n
    start = [0] * (n + 1)
    for k in range(inst.q):
        for j in range(eq_len[k]):
            start[eq_vars[3 * k + j] + 1] += 1
    for v in range(n):
        start[v + 1] += start[v]
    total = start[n]
    oe = [0] * total
    ow = [0] * total
    pos = start[:]
    for k in range(inst.q):
        for j in range(eq_len[k]):
            v = eq_vars[3 * k + j]
            p = pos[v]
            pos[v] = p + 1
            oe[p] = k
            ow[p] = eq_w[k]
    inst.occ_start = start
    inst.occ_eq = oe
    inst.occ_w = ow


def apply_clause_weights(inst: Instance, cweight: Sequence[int]) -> None:
    """Recalcula pesos y umbral con pesos por clausula (modo adaptativo).

    B = W - 4 * sum_C gamma_C.  Con gamma_C = 1 se recupera B = W - 4m.
    """
    W = 0
    mbar = 0
    e = 0
    for ci, lits in enumerate(inst.cl):
        w = inst.cw[ci]
        scale = (1 << (3 - w)) * cweight[ci]
        mbar += cweight[ci]
        for _ in range((1 << w) - 1):
            inst.eq_w[e] = scale
            W += scale
            e += 1
    inst.W = W
    inst.B = W - 4 * mbar
    n = inst.n
    pos = inst.occ_start[:]
    for k in range(inst.q):
        for j in range(inst.eq_len[k]):
            v = inst.eq_vars[3 * k + j]
            p = pos[v]
            pos[v] = p + 1
            inst.occ_w[p] = inst.eq_w[k]


# ---------------------------------------------------------------------------
# Evaluacion CNF
# ---------------------------------------------------------------------------


def cnf_satisfied_count(inst: Instance, bits: Sequence[int]) -> int:
    sat = 0
    for lits in inst.cl:
        for lit in lits:
            val = bits[abs(lit) - 1]
            if (lit > 0 and val) or (lit < 0 and not val):
                sat += 1
                break
    return sat


def cnf_verify(inst: Instance, bits: Sequence[int]) -> bool:
    return cnf_satisfied_count(inst, bits) == inst.m


# ---------------------------------------------------------------------------
# Estado lineal
# ---------------------------------------------------------------------------


class LinState:
    __slots__ = ("inst", "bits", "sat", "U")

    def __init__(self, inst: Instance, bits: Sequence[int]) -> None:
        self.inst = inst
        self.bits = list(bits)
        n = inst.n
        sat = [0] * inst.q
        U = 0
        eq_len = inst.eq_len
        eq_vars = inst.eq_vars
        eq_rhs = inst.eq_rhs
        eq_w = inst.eq_w
        b = self.bits
        for e in range(inst.q):
            parity = 0
            for j in range(eq_len[e]):
                parity ^= b[eq_vars[3 * e + j]]
            s = 1 if parity == eq_rhs[e] else 0
            sat[e] = s
            if not s:
                U += eq_w[e]
        self.sat = sat
        self.U = U

    def flip(self, v: int) -> int:
        """Devuelve el delta de U y NO modifica self.U (contrato del llamador)."""
        inst = self.inst
        sat = self.sat
        occ_eq = inst.occ_eq
        occ_w = inst.occ_w
        delta = 0
        for p in range(inst.occ_start[v], inst.occ_start[v + 1]):
            ei = occ_eq[p]
            if sat[ei]:
                sat[ei] = 0
                delta += occ_w[p]
            else:
                sat[ei] = 1
                delta -= occ_w[p]
        self.bits[v] ^= 1
        return delta


class CnfEval:
    """Evaluador incremental con lista de insatisfechas por intercambio."""

    __slots__ = ("inst", "bits", "cnt", "csat", "ulist", "upos", "unsat")

    def __init__(self, inst: Instance, bits: Sequence[int]) -> None:
        self.inst = inst
        self.bits = list(bits)
        m = inst.m
        self.cnt = [0] * m
        self.csat = [0] * m
        self.ulist = [0] * m
        self.upos = [-1] * m
        self.unsat = 0
        for ci, lits in enumerate(inst.cl):
            c = 0
            for lit in lits:
                val = self.bits[abs(lit) - 1]
                if (lit > 0 and val) or (lit < 0 and not val):
                    c += 1
            self.cnt[ci] = c
            self.csat[ci] = 1 if c > 0 else 0
            if c == 0:
                self.upos[ci] = self.unsat
                self.ulist[self.unsat] = ci
                self.unsat += 1

    def _add(self, ci: int) -> None:
        self.upos[ci] = self.unsat
        self.ulist[self.unsat] = ci
        self.unsat += 1

    def _remove(self, ci: int) -> None:
        pos = self.upos[ci]
        self.unsat -= 1
        last = self.ulist[self.unsat]
        self.ulist[pos] = last
        self.upos[last] = pos
        self.upos[ci] = -1

    def flip(self, v: int) -> int:
        inst = self.inst
        old = self.unsat
        value = self.bits[v]
        for p in range(inst.cocc_start[v], inst.cocc_start[v + 1]):
            ci = inst.cocc_ci[p]
            lit = inst.cl[ci][inst.cocc_pos[p]]
            was_true = (value == 1) if lit > 0 else (value == 0)
            c = self.cnt[ci]
            nc = c - 1 if was_true else c + 1
            if c == 0 and nc > 0:
                self._remove(ci)
            elif c > 0 and nc == 0:
                self._add(ci)
            self.cnt[ci] = nc
            self.csat[ci] = 1 if nc > 0 else 0
        self.bits[v] ^= 1
        return self.unsat - old


# ---------------------------------------------------------------------------
# Motor HESS
# ---------------------------------------------------------------------------


def int_pow(n: int, k: int) -> int:
    r = 1
    for _ in range(k):
        r *= n
    return r


def _move_at(n: int, order: int, t: int) -> tuple[int, ...]:
    if order == 1:
        return (t,)
    if order == 2:
        return (t // n, t % n)
    q = t // n
    return (q // n, q % n, t % n)


def random_start_bits(n: int, rng: Rng) -> list[int]:
    """Algoritmo RANDOM: muestra uniforme de {0,1}^n (un bit por extraccion)."""
    return [rng.bit() for _ in range(n)]


@dataclass
class HessResult:
    bits: list[int]
    cost: int
    steps: int
    improvements: int
    hes_cost: int
    hit_baseline: bool
    timed_out: bool


def hess_maxlin(
    inst: Instance,
    start: Sequence[int],
    order: int,
    variant: int,
    max_moves: int,
    rng: Rng | None,
    deadline: float | None,
    out_bits: list[int],
) -> HessResult:
    """Replica de ``hess_maxlin`` (hess_sat.c)."""
    n = inst.n
    st = LinState(inst, start)
    initial = st.U
    global_best = initial
    hes_best = initial
    out_bits[:] = st.bits
    steps = 0
    improvements = 0
    stop = False
    hit = False
    timed = False
    if initial == inst.B:
        return HessResult(out_bits[:], initial, 0, 0, initial, True, False)
    if variant == VAR_CLASSIC:
        glb = initial
        top = initial
    else:
        glb = INT64_MAX
        top = INT64_MAX
    nmoves = int_pow(n, order)
    since_check = 0
    while not stop:
        done = True
        restart = False
        for t in range(nmoves):
            mv = _move_at(n, order, t)
            delta = 0
            for v in mv:
                delta += st.flip(v)
            loc = st.U + delta
            steps += 1
            # El presupuesto se comprueba antes de cualquier break de
            # variante: en inf-break el break por reinicio ocurre en la
            # primera mejora de la epoca; comprobarlo despues dejaria
            # max_moves sin aplicar y el bucle no terminaria.
            if max_moves > 0 and steps >= max_moves:
                for v in reversed(mv):
                    st.flip(v)
                stop = True
                break
            if loc == inst.B:
                st.U = loc
                if loc < global_best:
                    global_best = loc
                    out_bits[:] = st.bits
                hit = True
                stop = True
                break
            if loc < glb:
                glb = loc
                st.U = loc
                if loc < top:
                    done = False
                    top = loc
                    hes_best = loc
                    improvements += 1
                    if loc < global_best:
                        global_best = loc
                        out_bits[:] = st.bits
                    if variant in (VAR_INF, VAR_INF_BREAK):
                        glb = INT64_MAX
                    if variant == VAR_INF_BREAK:
                        restart = True
                        break
            elif loc > glb:
                for v in reversed(mv):
                    st.flip(v)
            else:
                st.U = loc
            since_check += 1
            if (since_check & 4095) == 0 and deadline is not None and \
                    time.perf_counter() > deadline:
                timed = True
                stop = True
                break
        if stop:
            break
        if restart:
            if rng is not None:
                fresh = random_start_bits(n, rng)
                st = LinState(inst, fresh)
                glb = INT64_MAX
                top = INT64_MAX
            continue
        if done:
            break
        if deadline is not None and time.perf_counter() > deadline:
            timed = True
            break
    return HessResult(out_bits[:], global_best, steps, improvements, hes_best,
                       hit, timed)


def polish_maxlin(inst: Instance, bits: list[int]) -> int:
    """Primer volteo que reduce estrictamente U; devuelve los pasos."""
    st = LinState(inst, bits)
    steps = 0
    while st.U > inst.B:
        improved = False
        for v in range(inst.n):
            d = st.flip(v)
            if st.U + d < st.U:
                st.U += d
                steps += 1
                improved = True
                break
            st.flip(v)
        if not improved:
            break
    bits[:] = st.bits
    return steps


def polish_cnf(inst: Instance, bits: list[int]) -> int:
    """Pulido CNF con cola FIFO circular (Chained Local Search)."""
    ev = CnfEval(inst, bits)
    n = inst.n
    cap = n + 1
    queue = [0] * cap
    inq = [False] * n
    head = 0
    tail = 0
    count = 0
    for v in range(n):
        queue[tail] = v
        tail = (tail + 1) % cap
        count += 1
        inq[v] = True
    steps = 0
    while count > 0:
        v = queue[head]
        head = (head + 1) % cap
        count -= 1
        inq[v] = False
        d = ev.flip(v)
        if d < 0:
            steps += 1
            for p in range(inst.cocc_start[v], inst.cocc_start[v + 1]):
                ci = inst.cocc_ci[p]
                for lit in inst.cl[ci]:
                    u = abs(lit) - 1
                    if not inq[u]:
                        inq[u] = True
                        queue[tail] = u
                        tail = (tail + 1) % cap
                        count += 1
        else:
            ev.flip(v)
    bits[:] = ev.bits
    return steps


def walksat(
    inst: Instance,
    bits: Sequence[int],
    rng: Rng,
    max_flips: int,
    noise: float,
    best_bits: list[int],
) -> tuple[int, int]:
    """WalkSAT con ruido; devuelve (pasos, mejor_unsat) y escribe best_bits."""
    ev = CnfEval(inst, bits)
    n = inst.n
    best_bits[:] = ev.bits
    best_unsat = ev.unsat
    steps = 0
    for _ in range(max_flips):
        if ev.unsat == 0:
            break
        ci = ev.ulist[rng.rand_int(ev.unsat)]
        lits = inst.cl[ci]
        if not lits:
            break
        vars_ = [abs(lit) - 1 for lit in lits]
        if noise >= 1.0 or (rng.u32() >> 8) / 16777216.0 < noise:
            var = vars_[rng.rand_int(len(vars_))]
        else:
            best_v = vars_[0]
            best_d = 0
            first = True
            for cand in vars_:
                d = ev.flip(cand)
                ev.flip(cand)
                if first or d < best_d:
                    first = False
                    best_d = d
                    best_v = cand
            var = best_v
        ev.flip(var)
        steps += 1
        if ev.unsat < best_unsat:
            best_unsat = ev.unsat
            best_bits[:] = ev.bits
    return steps, best_unsat


# ---------------------------------------------------------------------------
# Configuracion y solver
# ---------------------------------------------------------------------------


@dataclass
class Config:
    orders: tuple[int, ...] = (1,)
    restarts: int = 3
    seed: int = 0
    variant: int = VAR_INF
    time_limit: float = 0.0
    max_moves: int = 0
    use_repair: bool = True
    walk_flips: int = 0
    adaptive: bool = False
    max_clause_weight: int = 8
    max_order_vars: int = 30


@dataclass
class SolveResult:
    status: str
    assignment: list[int]
    best_satisfied: int
    m: int
    steps: int
    restarts_used: int
    best_restart: int
    best_hits: int
    time: float
    verified: bool = False


def solve(inst: Instance, cfg: Config | None = None) -> SolveResult:
    cfg = cfg or Config()
    t0 = time.perf_counter()
    deadline = t0 + cfg.time_limit if cfg.time_limit > 0.0 else None
    n = inst.n
    bits0 = [0] * n

    if inst.trivial_unsat:
        return SolveResult("UNSAT", bits0, cnf_satisfied_count(inst, bits0),
                           inst.m, 0, 0, 0, 0, time.perf_counter() - t0)
    if inst.m == 0:
        return SolveResult("SAT", bits0, 0, 0, 0, 0, 0, 0,
                           time.perf_counter() - t0, verified=True)

    rng = Rng(cfg.seed)
    m = inst.m
    cweight = [1] * m
    # copia de trabajo: eq_w y occ_w son mutables en modo adaptativo
    work = Instance(**{**inst.__dict__})
    work.eq_w = inst.eq_w[:]
    work.occ_w = inst.occ_w[:]

    best_bits = [0] * n
    best_sat = cnf_satisfied_count(inst, best_bits)
    if best_sat == m:
        return SolveResult("SAT", best_bits, m, m, 0, 0, 0, 0,
                           time.perf_counter() - t0, verified=True)

    Rmax = cfg.restarts if cfg.restarts > 0 else 1
    rs_sat = [0] * Rmax
    total_steps = 0
    restarts_used = 0
    solved = False
    out_bits = [0] * n

    for restart in range(Rmax):
        if deadline is not None and time.perf_counter() > deadline:
            break
        restarts_used += 1
        local_best = 0
        start = random_start_bits(n, rng)
        stop_all = False
        for order in cfg.orders:
            if order < 1:
                continue
            if int_pow(n, order) > 2_000_000:
                continue
            if order >= 3 and n > cfg.max_order_vars:
                continue
            hr = hess_maxlin(work, start, order, cfg.variant, cfg.max_moves,
                             rng, deadline, out_bits)
            total_steps += hr.steps
            if hr.timed_out:
                stop_all = True
                break
            cand = out_bits[:]
            total_steps += polish_maxlin(work, cand)
            sat = cnf_satisfied_count(inst, cand)
            if sat > local_best:
                local_best = sat
            if sat > best_sat:
                best_sat = sat
                best_bits = cand[:]
            if sat == m and cnf_verify(inst, cand):
                solved = True
                best_bits = cand[:]
                break
            if cfg.use_repair:
                flips = cfg.walk_flips if cfg.walk_flips > 0 else max(100, 20 * n)
                wsteps, _wu = walksat(inst, cand, rng, flips, 0.5, out_bits)
                total_steps += wsteps
                cand = out_bits[:]
                sat = cnf_satisfied_count(inst, cand)
                if sat > local_best:
                    local_best = sat
                if sat > best_sat:
                    best_sat = sat
                    best_bits = cand[:]
                if sat == m and cnf_verify(inst, cand):
                    solved = True
                    best_bits = cand[:]
                    break
            cand = best_bits[:]
            total_steps += polish_cnf(inst, cand)
            sat = cnf_satisfied_count(inst, cand)
            if sat > local_best:
                local_best = sat
            if sat > best_sat:
                best_sat = sat
                best_bits = cand[:]
            if sat == m and cnf_verify(inst, cand):
                solved = True
                best_bits = cand[:]
                break
            if cfg.adaptive:
                for ci, lits in enumerate(inst.cl):
                    ok = False
                    for lit in lits:
                        val = best_bits[abs(lit) - 1]
                        if (lit > 0 and val) or (lit < 0 and not val):
                            ok = True
                            break
                    if not ok and cweight[ci] < cfg.max_clause_weight:
                        cweight[ci] += 1
                apply_clause_weights(work, cweight)
            if deadline is not None and time.perf_counter() > deadline:
                break
        rs_sat[restart] = local_best
        if solved or stop_all:
            break
        if deadline is not None and time.perf_counter() > deadline:
            break

    best_restart = 0
    best_hits = 0
    for r in range(restarts_used):
        if rs_sat[r] == best_sat:
            if best_restart == 0:
                best_restart = r + 1
            best_hits += 1
    if solved:
        verified = cnf_verify(inst, best_bits)
        return SolveResult("SAT", best_bits, best_sat, m, total_steps,
                           restarts_used, best_restart, best_hits,
                           time.perf_counter() - t0, verified=verified)
    return SolveResult("UNKNOWN", best_bits, best_sat, m, total_steps,
                       restarts_used, best_restart, best_hits,
                       time.perf_counter() - t0)


# ---------------------------------------------------------------------------
# Salida DIMACS
# ---------------------------------------------------------------------------


def dimacs_model(assignment: Sequence[int]) -> str:
    literals = " ".join(
        str(index + 1 if bit else -(index + 1))
        for index, bit in enumerate(assignment)
    )
    return f"v {literals} 0" if literals else "v 0"


def verify_sat(inst: Instance, bits: Sequence[int]) -> bool:
    return len(bits) == inst.n and cnf_satisfied_count(inst, bits) == inst.m


# ---------------------------------------------------------------------------
# Autopruebas (identicas en espiritu a hess_sat_c.exe --selftest)
# ---------------------------------------------------------------------------

SELFTEST_SAT = (
    "p cnf 4 6\n"
    "1 2 3 0\n"
    "-1 2 4 0\n"
    "1 -2 -3 0\n"
    "2 3 4 0\n"
    "-1 -3 4 0\n"
    "-2 -3 -4 0\n"
)


def selftest() -> int:
    failed = 0

    def check(name: str, ok: bool) -> None:
        nonlocal failed
        print(f"[{'OK' if ok else 'FALLO'}] {name}")
        if not ok:
            failed += 1

    # 1. identidad de Fourier sobre 2^10 asignaciones
    rng = Rng(12345)
    lines = ["p cnf 10 25"]
    for _ in range(25):
        a, b, c = rng.rand_int(10), rng.rand_int(9), rng.rand_int(8)
        if b >= a:
            b += 1
        if c >= a:
            c += 1
        if c >= b:
            c += 1
        la = a + 1 if rng.bit() else -(a + 1)
        lb = b + 1 if rng.bit() else -(b + 1)
        lc = c + 1 if rng.bit() else -(c + 1)
        lines.append(f"{la} {lb} {lc} 0")
    inst = parse_dimacs("\n".join(lines) + "\n")
    ok_u = True
    ok_id = True
    for mask in range(1 << 10):
        bits = [(mask >> v) & 1 for v in range(10)]
        sat = cnf_satisfied_count(inst, bits)
        st = LinState(inst, bits)
        if st.U != inst.B + 4 * (inst.m - sat):
            ok_u = False
        if inst.W - st.U != 4 * sat:
            ok_id = False
    check("identidad U = B + 4(m - sat) en las 2^10 asignaciones", ok_u)
    check("score = W - U = 4*sat en las 2^10 asignaciones", ok_id)

    # 2. flip incremental == evaluacion directa
    st = LinState(inst, [1] * 10)
    U = st.U
    r2 = Rng(999)
    ok_flip = True
    for _ in range(500):
        v = r2.rand_int(10)
        U += st.flip(v)
        rec = 0
        for e in range(inst.q):
            parity = 0
            for j in range(inst.eq_len[e]):
                parity ^= st.bits[inst.eq_vars[3 * e + j]]
            if parity != inst.eq_rhs[e]:
                rec += inst.eq_w[e]
        if rec != U:
            ok_flip = False
            break
    check("flip incremental == evaluacion directa (500 flips)", ok_flip)

    # 3. solve sobre instancia SAT pequena
    inst4 = parse_dimacs(SELFTEST_SAT)
    cfg = Config(orders=(1,), restarts=5, seed=1)
    res = solve(inst4, cfg)
    check("solve SAT (n=4)", res.status == "SAT" and res.verified)
    check("modelo verificado contra la CNF",
          res.status == "SAT" and cnf_verify(inst4, res.assignment))

    # 4. 3-CNF completa (8 clausulas sobre 3 variables): UNKNOWN
    unsat3 = parse_dimacs(
        "p cnf 3 8\n"
        "1 2 3 0\n1 2 -3 0\n1 -2 3 0\n1 -2 -3 0\n"
        "-1 2 3 0\n-1 2 -3 0\n-1 -2 3 0\n-1 -2 -3 0\n"
    )
    res = solve(unsat3, Config(orders=(1,), restarts=20, seed=1, max_moves=5000))
    check("UNSAT no se declara SAT (devuelve UNKNOWN)", res.status == "UNKNOWN")

    # 5. pulido CNF: maximo local debil y monotono
    rng = Rng(7)
    lines = ["p cnf 30 128"]
    for _ in range(128):
        a, b, c = rng.rand_int(30), rng.rand_int(29), rng.rand_int(28)
        if b >= a:
            b += 1
        if c >= a:
            c += 1
        if c >= b:
            c += 1
        la = a + 1 if rng.bit() else -(a + 1)
        lb = b + 1 if rng.bit() else -(b + 1)
        lc = c + 1 if rng.bit() else -(c + 1)
        lines.append(f"{la} {lb} {lc} 0")
    inst30 = parse_dimacs("\n".join(lines) + "\n")
    r3 = Rng(31)
    bits = random_start_bits(30, r3)
    before = inst30.m - cnf_satisfied_count(inst30, bits)
    polish_cnf(inst30, bits)
    after = inst30.m - cnf_satisfied_count(inst30, bits)
    ev = CnfEval(inst30, bits)
    weak = True
    for v in range(30):
        d = ev.flip(v)
        ev.flip(v)
        if d < 0:
            weak = False
    check("polish_cnf no empeora", after <= before)
    check("polish_cnf termina en maximo local debil", weak)

    # 6. presupuesto max_moves
    out = [0] * 4
    hr = hess_maxlin(inst4, [0, 0, 0, 0], 1, VAR_INF, 7, None, None, out)
    check("hess_maxlin respeta max_moves", hr.steps <= 7)

    # 7. equivalentes internos: U recomputado == delta acumulado
    st = LinState(inst30, bits)
    U = st.U
    r4 = Rng(77)
    ok_acc = True
    for _ in range(200):
        U += st.flip(r4.rand_int(30))
        if lin_unsat(inst30, st.bits) != U:
            ok_acc = False
            break
    check("U acumulado por deltas == U recalculado (200 flips)", ok_acc)

    print(f"selftest_hess_py: {'OK' if failed == 0 else 'FALLOS'}")
    return 0 if failed == 0 else 1


def lin_unsat(inst: Instance, bits: Sequence[int]) -> int:
    U = 0
    for e in range(inst.q):
        parity = 0
        for j in range(inst.eq_len[e]):
            parity ^= bits[inst.eq_vars[3 * e + j]]
        if parity != inst.eq_rhs[e]:
            U += inst.eq_w[e]
    return U


# ---------------------------------------------------------------------------
# CLI (mismas opciones y misma salida que hess_sat_c.exe)
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="HESS-SAT: referencia Python equivalente a hess_sat.c")
    p.add_argument("cnf", nargs="?", help="fichero DIMACS 3-CNF")
    p.add_argument("--restarts", type=int, default=3)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--orders", type=str, default="1")
    p.add_argument("--variant", choices=["classic", "inf", "inf-break"], default="inf")
    p.add_argument("--time-limit", type=float, default=0.0)
    p.add_argument("--max-moves", type=int, default=0)
    p.add_argument("--repair", type=int, default=1)
    p.add_argument("--walk-flips", type=int, default=0)
    p.add_argument("--adaptive", type=int, default=0)
    p.add_argument("--max-cost-weight", type=int, default=8)
    p.add_argument("--stats", action="store_true")
    p.add_argument("--quiet", action="store_true")
    p.add_argument("--selftest", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.selftest:
        return selftest()
    if args.cnf is None:
        print("error: falta el fichero CNF, o use --selftest", file=sys.stderr)
        return 2
    try:
        inst = parse_file(args.cnf)
    except (OSError, DimacsError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    orders = tuple(int(x) for x in args.orders.split(",") if x != "")
    cfg = Config(
        orders=orders,
        restarts=args.restarts,
        seed=args.seed,
        variant=VARIANT_CODE[args.variant],
        time_limit=args.time_limit,
        max_moves=args.max_moves,
        use_repair=args.repair != 0,
        walk_flips=args.walk_flips,
        adaptive=args.adaptive != 0,
        max_clause_weight=args.max_cost_weight,
    )
    if args.stats:
        print(f"c stat n={inst.n} m={inst.m} q={inst.q} W={inst.W} B={inst.B} "
              f"taut={inst.tautologies} restarts={cfg.restarts} seed={cfg.seed} "
              f"orders={orders[0] if orders else 0} variant={cfg.variant}")
    if inst.trivial_unsat:
        if args.stats:
            print(f"c stat status=UNSAT reason={inst.unsat_reason or 'trivial'} "
                  f"time=0.000000")
        print("s UNSATISFIABLE")
        return 20
    res = solve(inst, cfg)
    if args.stats:
        print(f"c stat status={res.status} verified={1 if res.verified else 0} "
              f"sat={res.best_satisfied}/{inst.m} "
              f"deficit={inst.m - res.best_satisfied} steps={res.steps} "
              f"restarts_used={res.restarts_used} best_restart={res.best_restart} "
              f"best_hits={res.best_hits} "
              f"unsat_candidate={1 if res.status == 'UNKNOWN' else 0} "
              f"time={res.time:.6f}")
    if res.status == "SAT":
        if res.verified and not args.quiet:
            print(dimacs_model(res.assignment))
        print("s SATISFIABLE")
        return 10
    print("s UNKNOWN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
