#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Equivalencia bit a bit entre hess_sat.py (raiz) y hess_sat.c (raiz).

Ambas implementaciones comparten parser, estructuras (ocurrencias CSR, lista de
insatisfechas con borrado por intercambio, cola circular en el pulido CNF),
generador (splitmix64 + xorshift64*) y orden de operaciones. Para una misma
instancia y las mismas opciones **sin presupuesto de reloj** deben producir el
mismo estado, los mismos pasos, los mismos reinicios usados, el mismo mejor
reinicio, el mismo deficit y el mismo modelo.

El test ejecuta las dos implementaciones como procesos independientes sobre las
instancias de res/equiv/ y compara los campos de 'c stat' uno a uno, mas la
linea del modelo. Cualquier diferencia es un fallo.

Uso: python equiv_test.py [--orders 1] [--restarts 8] [--seed 1]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from paths import RES, hess_py, require_exe

#: campos que deben coincidir exactamente (se excluyen los de tiempo)
CAMPOS = ("status", "verified", "sat", "deficit", "steps", "restarts_used",
          "best_restart", "best_hits")


def parse(stdout: str) -> dict:
    kv: dict[str, str] = {}
    model: list[int] = []
    for line in stdout.splitlines():
        s = line.strip()
        if s.startswith("c stat status="):
            for tok in s.split()[2:]:
                if "=" in tok:
                    k, v = tok.split("=", 1)
                    kv[k] = v
        elif s.startswith("v "):
            model = [int(t) for t in s[2:].split() if t != "0"]
    return {"kv": kv, "model": model}


def run(cmd: list[str]) -> dict:
    p = subprocess.run(cmd, capture_output=True, text=True)
    d = parse(p.stdout)
    d["rc"] = p.returncode
    return d


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orders", default="1")
    ap.add_argument("--restarts", default="8")
    ap.add_argument("--seed", default="1")
    ap.add_argument("--variant", default="inf")
    a = ap.parse_args()

    exe = require_exe()
    py = hess_py()
    insts = sorted((RES / "equiv").glob("*.cnf"))
    if not insts:
        print("no hay instancias en hess/res/equiv")
        return 2

    common = ["--restarts", a.restarts, "--seed", a.seed,
              "--orders", a.orders, "--variant", a.variant, "--stats"]
    bad = 0
    print(f"espejo: {py}")
    print(f"binario: {exe}")
    print(f"opciones: orders={a.orders} restarts={a.restarts} "
          f"seed={a.seed} variant={a.variant}\n")
    for cnf in insts:
        c = run([exe, str(cnf)] + common)
        p = run([sys.executable, str(py), str(cnf)] + common)
        difs = [k for k in CAMPOS if c["kv"].get(k) != p["kv"].get(k)]
        if c["model"] != p["model"]:
            difs.append("modelo")
        if c["rc"] != p["rc"]:
            difs.append("codigo_salida")
        ok = not difs
        bad += 0 if ok else 1
        print(f"{'OK ' if ok else 'DIF'} {cnf.name:22s} "
              f"status={c['kv'].get('status')} steps={c['kv'].get('steps')} "
              f"reinicios={c['kv'].get('restarts_used')} "
              f"sat={c['kv'].get('sat')} modelo={len(c['model'])} vars"
              + ("" if ok else f"   discrepancias: {difs}"))
    print(f"\nequiv_test: {len(insts)-bad}/{len(insts)} identicos bit a bit")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
