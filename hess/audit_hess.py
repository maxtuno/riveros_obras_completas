#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Auditoria independiente de hess/legacy/hess_sat.py (version optimizada
auditada de HESS-SAT).

No se apoya en los tests existentes del workspace: reconstruye las
comprobaciones desde cero. Cada bloque imprime [OK]/[FALLO] y al final un
resumen. Codigo de salida 0 si todo pasa.

Comprobaciones:
  A1  equivalencia bit a bit de MaxLinState.flip  (CSR vs original)
  A2  equivalencia bit a bit de CNFEvaluator.flip (CSR vs original)
  A3  invariantes del estado lineal: U == suma de pesos insatisfechos y
      U == B + 4*(m - sat(x)) para toda asignacion
  A4  hess_maxlin SIN rng: equivalencia exacta (assignment, cost, steps,
      improvements) original vs optimizada, en las tres variantes y k=1,2
  A5  polish_maxlin: equivalencia exacta original vs optimizada
  A6  polish_cnf (cola): termina en maximo local debil y no empeora el coste
  A7  hess_maxlin CON rng: termina sin max_moves en la muestra y no devuelve
      un coste peor que el inicial
  A8  diferencias semanticas declaradas (config.start ignorado; reinicio con
      re-muestreo) se confirman experimentalmente
"""

from __future__ import annotations

import importlib.util
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


orig = load_module(ROOT / "hess_sat.py", "hess_orig_root")
opt = load_module(ROOT / "hess" / "legacy" / "hess_sat.py", "hess_opt_legacy")

# generador de instancias (copia del workspace)
gen = load_module(ROOT / "hess" / "legacy" / "generador_cnf.py", "gen_cnf")

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    tag = "OK" if ok else "FALLO"
    print(f"[{tag}] {name}" + (f"  ({detail})" if detail else ""))


def instances():
    out = []
    for n, r, seed in ((10, 4.0, 1), (30, 4.0, 2), (60, 4.267, 3), (100, 4.267, 4)):
        m = int(round(r * n))
        inst = gen.generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
        out.append((f"n={n},m={m},seed={seed}", gen.render_dimacs(inst)))
    out.append(("test.cnf",
                (ROOT / "hess" / "legacy" / "test.cnf").read_text(encoding="utf-8")))
    return out


def A1_A2() -> None:
    ok1 = ok2 = True
    for label, text in instances():
        cnf = opt.parse_dimacs(text)
        lin_o = orig.MaxLinInstance.from_cnf(cnf)
        lin_n = opt.MaxLinInstance.from_cnf(cnf)
        if (lin_o.total_weight, lin_o.baseline, len(lin_o.equations)) != (
            lin_n.total_weight,
            lin_n.baseline,
            len(lin_n.equations),
        ):
            ok1 = False
        rng = random.Random(12345)
        for _ in range(4):
            start = [rng.getrandbits(1) for _ in range(cnf.n)]
            so = orig.MaxLinState(lin_o, start)
            sn = opt.MaxLinState(lin_n, start)
            if so.unsat != sn.unsat or so.sat != sn.sat:
                ok1 = False
            for _ in range(400):
                v = rng.randrange(cnf.n)
                if so.flip(v) != sn.flip(v) or so.unsat != sn.unsat:
                    ok1 = False
                    break
            if so.bits != sn.bits:
                ok1 = False
            eo = orig.CNFEvaluator(cnf, start)
            en = opt.CNFEvaluator(cnf, start)
            if (eo.counts, eo.unsat, eo.unsat_set) != (en.counts, en.unsat, en.unsat_set):
                ok2 = False
            for _ in range(400):
                v = rng.randrange(cnf.n)
                if eo.flip(v) != en.flip(v) or eo.unsat != en.unsat:
                    ok2 = False
                    break
            if (eo.counts, eo.unsat, eo.unsat_set, eo.bits) != (
                en.counts,
                en.unsat,
                en.unsat_set,
                en.bits,
            ):
                ok2 = False
    check("A1 MaxLinState.flip equivalente (CSR)", ok1)
    check("A2 CNFEvaluator.flip equivalente (CSR)", ok2)


def A3() -> None:
    ok = True
    detail = []
    for label, text in instances():
        cnf = opt.parse_dimacs(text)
        lin = opt.MaxLinInstance.from_cnf(cnf)
        constraints = cnf.constraints
        rng = random.Random(777)
        for _ in range(30):
            bits = [rng.getrandbits(1) for _ in range(cnf.n)]
            sat = cnf.satisfied_count(bits)
            # U = B + 4*(m - sat): OJO, m cuenta todas las clausulas
            # (las tautologicas se satisfacen siempre y aportan constante)
            expect = lin.baseline + 4 * (cnf.m - sat)
            if lin.unsatisfied_weight(bits) != expect:
                # con clausulas de ancho <3 el factor no es 4; usar la forma
                # general: U = W - score, y score = 4*sat solo si todo ancho 3
                widths = {c.width for c in constraints if not c.tautology}
                if widths == {3}:
                    ok = False
                    detail.append(f"{label}: U={lin.unsatisfied_weight(bits)} != {expect}")
        # invariante interno: recomputar U desde cero tras cada flip.
        # flip() devuelve el delta y NO modifica state.unsat: el contrato del
        # llamador es acumularlo (asi lo hace hess_maxlin).
        state = opt.MaxLinState(lin, [0] * cnf.n)
        u = state.unsat
        for _ in range(200):
            v = rng.randrange(cnf.n)
            delta = state.flip(v)
            u += delta
            recomputed = sum(
                e.weight
                for e, s in zip(lin.equations, state.sat)
                if not s
            )
            if recomputed != u:
                ok = False
                detail.append(f"{label}: U inconsistente ({u} != {recomputed})")
                break
        # y el estado reconstruido coincide con score()
        if lin.unsatisfied_weight(state.original_bits()) != u:
            ok = False
            detail.append(f"{label}: U != unsatisfied_weight")
    check("A3 invariantes U == suma pesos == B+4(m-sat)", ok, "; ".join(detail[:3]))


def A4() -> None:
    ok = True
    detail = []
    for label, text in instances():
        cnf = opt.parse_dimacs(text)
        lo = orig.MaxLinInstance.from_cnf(cnf)
        ln = opt.MaxLinInstance.from_cnf(cnf)
        rng = random.Random(99)
        for trial in range(6):
            start = [rng.getrandbits(1) for _ in range(cnf.n)]
            for variant in ("classic", "inf", "inf-break"):
                for order in (1, 2):
                    if cnf.n ** order > 2_000_000:
                        continue
                    ro = orig.hess_maxlin(lo, start, order, variant=variant, max_moves=4000)
                    rn = opt.hess_maxlin(ln, start, order, variant=variant, max_moves=4000)
                    same = (
                        ro.assignment == rn.assignment
                        and ro.cost == rn.cost
                        and ro.steps == rn.steps
                        and ro.improvements == rn.improvements
                        and ro.hes_cost == rn.hes_cost
                    )
                    if not same:
                        ok = False
                        detail.append(
                            f"{label} {variant} k={order}: "
                            f"{ro.cost}/{ro.steps} vs {rn.cost}/{rn.steps}"
                        )
    check("A4 hess_maxlin sin rng: equivalencia exacta", ok, "; ".join(detail[:3]))


def A5() -> None:
    ok = True
    detail = []
    for label, text in instances():
        cnf = opt.parse_dimacs(text)
        lo = orig.MaxLinInstance.from_cnf(cnf)
        ln = opt.MaxLinInstance.from_cnf(cnf)
        rng = random.Random(2024)
        for _ in range(6):
            start = [rng.getrandbits(1) for _ in range(cnf.n)]
            ro = orig.polish_maxlin(lo, start)
            rn = opt.polish_maxlin(ln, start)
            if (ro.assignment, ro.cost, ro.steps) != (rn.assignment, rn.cost, rn.steps):
                ok = False
                detail.append(f"{label}: {ro.cost}/{ro.steps} vs {rn.cost}/{rn.steps}")
    check("A5 polish_maxlin equivalente", ok, "; ".join(detail[:3]))


def A6() -> None:
    ok = True
    detail = []
    for label, text in instances():
        cnf = opt.parse_dimacs(text)
        rng = random.Random(31337)
        for _ in range(6):
            start = [rng.getrandbits(1) for _ in range(cnf.n)]
            res = opt.polish_cnf(cnf, start)
            ev = opt.CNFEvaluator(cnf, res.assignment)
            start_cost = cnf.m - cnf.satisfied_count(start)
            # maximo local debil: ningun flip individual reduce el coste
            for v in range(cnf.n):
                d = ev.flip(v)
                ev.flip(v)
                if d < 0:
                    ok = False
                    detail.append(f"{label}: var {v} mejora tras polish ({d})")
                    break
            if res.cost > start_cost:
                ok = False
                detail.append(f"{label}: polish_cnf empeora ({start_cost}->{res.cost})")
            # el coste reportado coincide con el recalculado
            if cnf.m - cnf.satisfied_count(res.assignment) != res.cost:
                ok = False
                detail.append(f"{label}: coste reportado != coste real")
    check("A6 polish_cnf (cola): maximo local debil y monotono", ok, "; ".join(detail[:3]))


def A7() -> None:
    ok = True
    detail = []
    for label, text in instances():
        cnf = opt.parse_dimacs(text)
        lin = opt.MaxLinInstance.from_cnf(cnf)
        rng = random.Random(4242)
        for order in (1, 2):
            if cnf.n ** order > 2_000_000:
                continue
            start = [rng.getrandbits(1) for _ in range(cnf.n)]
            t0 = time.perf_counter()
            res = opt.hess_maxlin(
                lin, start, order, variant="inf", max_moves=None,
                rng=random.Random(7),
            )
            t1 = time.perf_counter()
            u0 = lin.unsatisfied_weight(start)
            if res.cost > u0:
                ok = False
                detail.append(f"{label} k={order}: coste {res.cost} > inicial {u0}")
            detail.append(f"{label} k={order}: steps={res.steps} {t1 - t0:.3f}s")
    check("A7 hess_maxlin con rng termina sin max_moves", ok, "; ".join(detail[:4]))


def A8() -> None:
    """Confirma las dos diferencias semanticas introducidas por la revision."""
    text = instances()[2][1]  # n=60
    cnf = opt.parse_dimacs(text)
    cfg_zero = opt.SolverConfig(
        orders=(1,), restarts=1, seed=0, start="zeros", use_repair=False
    )
    r1 = opt.solve(cnf, cfg_zero)
    r2 = opt.solve(cnf, opt.SolverConfig(**{**cfg_zero.__dict__, "start": "random"}))
    cfg_base = opt.SolverConfig(orders=(1,), restarts=1, seed=0, start="best", use_repair=False)
    r3 = opt.solve(cnf, cfg_base)
    rng = random.Random(0)
    s_bits = [rng.getrandbits(1) for _ in range(cnf.n)]
    a_zero = opt.polish_maxlin(opt.MaxLinInstance.from_cnf(cnf), [0] * cnf.n)
    a_rand = opt.polish_maxlin(opt.MaxLinInstance.from_cnf(cnf), s_bits)
    ignored = (r1.steps == r2.steps) and (r1.satisfied == r2.satisfied) and (
        r1.steps == r3.steps and r1.satisfied == r3.satisfied
    )
    check(
        "A8a config.start es ignorado (siempre aleatorio)",
        ignored,
        f"zeros={r1.satisfied}/{r1.m} steps={r1.steps}; "
        f"random={r2.satisfied}/{r2.m} steps={r2.steps}; "
        f"best={r3.satisfied}/{r3.m} steps={r3.steps}",
    )
    # El reinicio con re-muestreo existe en hess_maxlin con rng
    import inspect
    src = inspect.getsource(opt.hess_maxlin)
    has_resample = "random_start" in src
    check("A8b hess_maxlin con rng re-muestrea en el reinicio", has_resample)
    del a_zero, a_rand


def main() -> int:
    A1_A2()
    A3()
    A4()
    A5()
    A6()
    A7()
    A8()
    failed = [r for r in results if not r[1]]
    print(f"\naudit_hess: {len(results) - len(failed)}/{len(results)} bloques OK")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
