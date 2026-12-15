#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprobacion cruzada independiente: hess_sat.c vs hess/legacy/hess_sat.py.

Para cada instancia:
  * ejecuta la version Python optimizada auditada (orders=(1,), R reinicios,
    semilla 1);
  * ejecuta hess_sat_c con los mismos parametros;
  * verifica cada modelo SAT con un verificador Python independiente del C;
  * compara estado (SAT/UNKNOWN) y orden de magnitud de los pasos.

Los generadores aleatorios difieren (Mersenne Twister en el Python antiguo,
xorshift64* en el C), de modo que las trayectorias no son identicas; la
comprobacion es de contrato (sonoridad del modelo) y de acuerdo estadistico de
cobertura. La equivalencia bit a bit con el espejo actual hess_sat.py se
comprueba en equiv_test.py.

Uso: python cross_check.py
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bench import verify_model  # verificador independiente
from paths import LEGACY, require_exe
import gen_instances


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


hess_py = load(LEGACY / "hess_sat.py", "hess_py_legacy")

RESTARTS = 64
SEED = 1


def run_py(path: Path):
    cnf = hess_py.parse_file(path)
    cfg = hess_py.SolverConfig(orders=(1,), restarts=RESTARTS, seed=SEED,
                               use_repair=True, start="random")
    r = hess_py.solve(cnf, cfg)
    ok = ""
    if r.status == "SAT":
        bits = r.assignment
        model = [(i + 1) if b else -(i + 1) for i, b in enumerate(bits)]
        ok = "1" if verify_model(path, model) else "0"
    return r.status, r.steps, ok


def run_c(path: Path):
    cmd = [require_exe(), str(path), "--restarts", str(RESTARTS),
           "--seed", str(SEED), "--orders", "1", "--repair", "1", "--stats"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    status, steps, model = "UNKNOWN", "", []
    for line in p.stdout.splitlines():
        s = line.strip()
        if s.startswith("c stat status="):
            kv = dict(t.split("=", 1) for t in s.split()[2:])
            status = kv["status"]
            steps = kv["steps"]
        elif s.startswith("v "):
            model = [int(t) for t in s[2:].split() if t != "0"]
    ok = ""
    if status == "SAT" and model:
        ok = "1" if verify_model(path, model) else "0"
    return status, int(steps) if steps else 0, ok


def main() -> int:
    tmp = Path("res/cross")
    tmp.mkdir(parents=True, exist_ok=True)
    rows = []
    for n in (40, 60, 80, 100, 120):
        for i in range(4):
            seed = 500000 + n * 100 + i
            p = tmp / f"n{n:04d}_s{seed}.cnf"
            p.write_text(gen_instances.gen(n, 4.267, seed), encoding="utf-8")
            ps, psteps, pok = run_py(p)
            cs, csteps, cok = run_c(p)
            rows.append((n, seed, ps, psteps, pok, cs, csteps, cok))
            print(f"n={n:4d} seed={seed} | py: {ps:7s} steps={psteps:9d} model_ok={pok or '-':1s} "
                  f"| c: {cs:7s} steps={csteps:9d} model_ok={cok or '-':1s}")
    bad = [r for r in rows if (r[4] == "0") or (r[7] == "0")]
    sat_py = sum(1 for r in rows if r[2] == "SAT")
    sat_c = sum(1 for r in rows if r[5] == "SAT")
    print(f"\ncross_check: py SAT={sat_py}/{len(rows)}, c SAT={sat_c}/{len(rows)}, "
          f"modelos invalidos={len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
