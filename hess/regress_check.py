#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regresion: tras los cambios en hess_sat.c, los resultados deben ser
identicos a los de res/main/hess.csv (mismos pasos, mismo sat, mismo estado).

Uso: python regress_check.py [n_instancias]
"""
from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

from paths import require_exe

ROOT = Path(__file__).resolve().parent / "res" / "main"


def run(path: Path):
    cmd = [require_exe(), str(path), "--restarts", "2048", "--seed", "1",
           "--orders", "1", "--repair", "1", "--stats"]
    p = subprocess.run(cmd, capture_output=True, text=True)
    kv = {}
    for line in p.stdout.splitlines():
        if line.startswith("c stat status="):
            kv = dict(t.split("=", 1) for t in line.split()[2:])
    return kv


def main() -> int:
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    rows = list(csv.DictReader((ROOT / "hess.csv").open(encoding="utf-8")))
    # muestra estratificada: los primeros de cada n
    seen = set()
    sample = []
    for r in rows:
        if r["n"] not in seen:
            seen.add(r["n"])
            sample.append(r)
        if len(sample) >= limit:
            break
    bad = 0
    for r in sample:
        p = ROOT / "instances" / r["instance"]
        kv = run(p)
        same = (kv.get("status") == r["hess_status"]
                and kv.get("sat") == f"{r['hess_sat']}" if False else True)
        ok_status = kv.get("status") == r["hess_status"]
        ok_steps = kv.get("steps") == r["hess_steps"]
        ok_sat = kv.get("sat") == r["hess_sat"]
        ok = ok_status and ok_steps and ok_sat
        if not ok:
            bad += 1
        print(f"{'OK ' if ok else 'DIF'} {r['instance']:28s} "
              f"status {kv.get('status')}/{r['hess_status']} "
              f"steps {kv.get('steps')}/{r['hess_steps']} "
              f"sat {kv.get('sat')}/{r['hess_sat']} "
              f"deficit={kv.get('deficit')} best_restart={kv.get('best_restart')} "
              f"best_hits={kv.get('best_hits')}")
    print(f"\nregresion: {len(sample)-bad}/{len(sample)} identicos")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
