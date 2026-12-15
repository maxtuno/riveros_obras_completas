#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extension de la curva HESS mas alla del alcance de certificacion de SLIME.

Para cada n de la lista se generan G instancias 3-SAT uniformes con ratio fijo
y se ejecuta hess_sat_c con R reinicios fijos (sin limite de tiempo). Cada
modelo devuelto se verifica con el verificador Python independiente, de modo
que una instancia resuelta queda certificada SAT por su propio modelo
independientemente de SLIME.

Metrica: fraccion de instancias generadas resueltas y tiempo/pasos de las
resueltas. (Parte de las instancias no certificadas son UNSAT y no son
resolubles por contrato: HESS no prueba insatisfacibilidad.)

Uso:
  python extend.py --sizes 350,400,500 --gen 48 --restarts 2048 --outdir res/ext
"""
from __future__ import annotations

import argparse
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gen_instances
from bench import run_hess

FIELDS = ["n", "seed", "instance", "ratio", "restarts", "seed_hess",
          "hess_status", "hess_model_ok", "hess_steps", "hess_restarts_used",
          "hess_sec", "hess_wall"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", type=str, required=True)
    ap.add_argument("--ratio", type=float, default=4.267)
    ap.add_argument("--gen", type=int, default=48)
    ap.add_argument("--restarts", type=int, default=2048)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--orders", type=str, default="1")
    ap.add_argument("--timeout", type=float, default=300.0)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--outdir", type=Path, default=Path("res/ext"))
    args = ap.parse_args()

    outdir = args.outdir
    inst_dir = outdir / "instances"
    inst_dir.mkdir(parents=True, exist_ok=True)
    exts_csv = outdir / "ext.csv"
    done = set()
    if exts_csv.exists():
        done = {r["instance"] for r in csv.DictReader(exts_csv.open(encoding="utf-8"))}

    items = []
    for n in [int(x) for x in args.sizes.split(",")]:
        for i in range(args.gen):
            seed = 800000 + n * 1000 + i
            p = inst_dir / f"r{int(round(args.ratio*1000))}_n{n:04d}_s{seed}.cnf"
            if not p.exists():
                p.write_text(gen_instances.gen(n, args.ratio, seed), encoding="utf-8")
            if p.name in done:
                continue
            items.append((n, seed, p))
    print(f"pendientes: {len(items)}", file=sys.stderr)

    def work(item):
        n, seed, p = item
        h = run_hess(p, args.restarts, args.seed, args.orders, args.timeout, 1)
        row = {"n": n, "seed": seed, "instance": p.name, "ratio": args.ratio,
               "restarts": args.restarts, "seed_hess": args.seed}
        row.update({k: h[k] for k in ("hess_status", "hess_model_ok", "hess_steps",
                                      "hess_restarts_used", "hess_sec", "hess_wall")})
        return row

    if items:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            rows = list(ex.map(work, items))
        new = not exts_csv.exists()
        with exts_csv.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerows(rows)
        print(f"filas escritas: {len(rows)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
