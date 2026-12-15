#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Presupuesto de reinicios creciente sobre las instancias que HESS dejo en
UNKNOWN con R=2048 (todas con n >= 290, todas timeouts de SLIME).

Pregunta: se queda corto R=2048? Si alguna instancia SAT no se resuelve por
falta de reinicios, aparecera aqui como SAT al subir R.

Escribe res/all/bigR.csv de forma reanudable.

Uso: python bigR.py --restarts 8192 --workers 12
     python bigR.py --restarts 32768 --workers 12
"""
from __future__ import annotations

import argparse
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import run_hess

FIELDS = ["restarts", "n", "instance", "slime_status", "hess_status",
          "hess_model_ok", "hess_sat", "hess_deficit", "hess_steps",
          "hess_restarts_used", "hess_best_restart", "hess_best_hits",
          "hess_sec", "hess_wall"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--restarts", type=int, default=8192)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--timeout", type=float, default=1800.0)
    ap.add_argument("--only-unknown", action="store_true", default=True)
    ap.add_argument("--sizes", type=str, default="")
    ap.add_argument("--limit", type=int, default=0,
                    help="procesar como maximo K pendientes (0 = todos)")
    ap.add_argument("--out", type=Path, default=Path("res/all/bigR.csv"))
    args = ap.parse_args()

    base = Path("res/all/hess_all.csv")
    rows = list(csv.DictReader(base.open(encoding="utf-8")))
    targets = [r for r in rows
               if r["hess_status"] == "UNKNOWN" and int(r["n"]) >= 290]
    if args.sizes:
        keep = {x.strip() for x in args.sizes.split(",")}
        targets = [r for r in targets if r["n"] in keep]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if args.out.exists():
        done = {(r["instance"], r["restarts"])
                for r in csv.DictReader(args.out.open(encoding="utf-8"))}
    todo = [r for r in targets
            if (r["instance"], str(args.restarts)) not in done]
    print(f"objetivo {len(targets)}, pendientes {len(todo)}", file=sys.stderr)
    if args.limit:
        todo = todo[: args.limit]

    def work(r):
        p = Path("res/main/instances") / r["instance"]
        h = run_hess(p, args.restarts, args.seed, "1", args.timeout, 1)
        return {"restarts": args.restarts, "n": r["n"], "instance": r["instance"],
                "slime_status": r["slime_status"],
                **{k: h[k] for k in ("hess_status", "hess_model_ok", "hess_sat",
                                     "hess_deficit", "hess_steps",
                                     "hess_restarts_used", "hess_best_restart",
                                     "hess_best_hits", "hess_sec", "hess_wall")}}

    if todo:
        new = not args.out.exists()
        sat = 0
        with args.out.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new:
                w.writeheader()
            with ThreadPoolExecutor(max_workers=args.workers) as ex:
                for r in ex.map(work, todo):
                    w.writerow(r)
                    fh.flush()
                    if r["hess_status"] == "SAT":
                        sat += 1
        print(f"escritas {len(todo)} filas; SAT nuevas: {sat}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
