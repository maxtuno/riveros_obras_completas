#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Evaluacion de HESS sobre TODAS las instancias del estudio (SAT, UNSAT y
timeouts de SLIME), con R reinicios fijos y sin presupuesto de reloj.

Objetivo: comprobar que HESS no devuelve UNKNOWN por falta de presupuesto en
ninguna instancia SAT, y que
    HESS=SAT      <->  SLIME=SAT      (certificados cruzados)
    HESS=UNKNOWN   =>  SLIME=UNSAT    (en las que SLIME certifica)

Guarda res/all/hess_all.csv con una fila por instancia y las estadisticas del
comportamiento (deficit, best_hits, best_restart, pasos, tiempo).

Se puede reanudar: omite las filas ya presentes.

Uso:
  python eval_all.py --restarts 2048 --workers 12
  python eval_all.py --restarts 2048 --sizes 40,60 --workers 12
"""
from __future__ import annotations

import argparse
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import run_hess

FIELDS = ["n", "seed", "instance", "slime_status", "slime_wall", "slime_sec",
          "restarts", "hess_seed", "hess_status", "hess_verified_c",
          "hess_model_ok", "hess_sat", "hess_deficit", "hess_steps",
          "hess_restarts_used", "hess_best_restart", "hess_best_hits",
          "hess_sec", "hess_wall"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=Path("res/main"))
    ap.add_argument("--out", type=Path, default=Path("res/all/hess_all.csv"))
    ap.add_argument("--restarts", type=int, default=2048)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--orders", type=str, default="1")
    ap.add_argument("--variant", type=str, default="inf")
    ap.add_argument("--repair", type=int, default=1)
    ap.add_argument("--timeout", type=float, default=600.0)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--sizes", type=str, default="")
    args = ap.parse_args()

    cert = list(csv.DictReader((args.dir / "certify.csv").open(encoding="utf-8")))
    if args.sizes:
        keep = {x.strip() for x in args.sizes.split(",")}
        cert = [r for r in cert if r["n"] in keep]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if args.out.exists():
        done = {(r["instance"], r["restarts"], r["hess_seed"])
                for r in csv.DictReader(args.out.open(encoding="utf-8"))}

    todo = [r for r in cert
            if (r["instance"], str(args.restarts), str(args.seed)) not in done]
    print(f"certificadas: {len(cert)}  pendientes: {len(todo)}", file=sys.stderr)

    def work(r):
        p = args.dir / "instances" / r["instance"]
        h = run_hess(p, args.restarts, args.seed, args.orders, args.timeout,
                     args.repair, variant=args.variant)
        return {
            "n": r["n"], "seed": r["seed"], "instance": r["instance"],
            "slime_status": r["slime_status"], "slime_wall": r["slime_wall"],
            "slime_sec": r["slime_sec"], "restarts": args.restarts,
            "hess_seed": args.seed, **h,
        }

    if todo:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            rows = list(ex.map(work, todo))
        new = not args.out.exists()
        with args.out.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new:
                w.writeheader()
            for r in rows:
                w.writerow(r)
        print(f"escritas {len(rows)} filas en {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
