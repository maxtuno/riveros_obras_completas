#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Control negativo: HESS-C sobre las instancias que SLIME certifica UNSAT.

El contrato de HESS no incluye completitud, de modo que el resultado esperado
es UNKNOWN en todas ellas y, en particular, ningun SAT (un SAT solo se emite
tras verificar el modelo contra la CNF, asi que un SAT sobre una instancia
UNSAT seria a la vez un falso positivo y un bug de verificacion).

Uso: python unsat_check.py --dir res/main --out res/main/unsat_check.csv
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import run_hess


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=Path("res/main"))
    ap.add_argument("--restarts", type=int, default=2048)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--orders", type=str, default="1")
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--workers", type=int, default=12)
    args = ap.parse_args()

    cert = list(csv.DictReader((args.dir / "certify.csv").open(encoding="utf-8")))
    unsat = [r for r in cert if r["slime_status"] == "UNSAT"]
    print(f"instancias certificadas UNSAT por SLIME: {len(unsat)}", file=sys.stderr)

    def work(r):
        p = args.dir / "instances" / r["instance"]
        h = run_hess(p, args.restarts, args.seed, args.orders, args.timeout, 1)
        return {"n": r["n"], "instance": r["instance"], **h}

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        rows = list(ex.map(work, unsat))

    out = args.dir / "unsat_check.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    c = Counter(r["hess_status"] for r in rows)
    print("estados HESS sobre UNSAT:", dict(c))
    bad = [r for r in rows if r["hess_status"] == "SAT" or r["hess_model_ok"] == "1"]
    print(f"falsos SAT: {len(bad)}")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
