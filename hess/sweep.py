#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Barrido de parametros de HESS-C sobre el conjunto del estudio.

Dos familias de configuracion, reanudables y con la misma salida:

  A. presupuesto de reinicios: R en {8, 32, 128, 512, 2048}
     (para la curva cobertura-vs-R y para el estudio del detector de UNSAT)
  B. variante / orden / reparacion / adaptativo con R fijo

Cada fila guarda: estado, sat, deficit, pasos, reinicios usados, best_restart,
best_hits, tiempo interno y de pared. El modelo, si lo hay, se verifica con un
verificador Python independiente del C.

Uso:
  python sweep.py --family restarts --sizes 100,150,200,230,260
  python sweep.py --family options  --sizes 150,200,230 --per-n 12
"""
from __future__ import annotations

import argparse
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from bench import run_hess

FIELDS = ["family", "config", "n", "instance", "slime_status", "restarts",
          "orders", "variant", "repair", "adaptive", "hess_seed",
          "hess_status", "hess_verified_c", "hess_model_ok", "hess_sat",
          "hess_deficit",
          "hess_steps", "hess_restarts_used", "hess_best_restart",
          "hess_best_hits", "hess_sec", "hess_wall", "timeout"]


def load_instances(inst_dir: Path, cert_csv: Path, sizes: set[str], per_n: int):
    cert = list(csv.DictReader(cert_csv.open(encoding="utf-8")))
    rows = []
    for n in sorted({r["n"] for r in cert}, key=int):
        if sizes and n not in sizes:
            continue
        sub = [r for r in cert if r["n"] == n]
        # estratificado: mitad SAT mitad UNSAT/TIMEOUT, en orden de fichero
        sat = [r for r in sub if r["slime_status"] == "SAT"]
        oth = [r for r in sub if r["slime_status"] != "SAT"]
        k = per_n // 2
        pick = sat[:k] + oth[:per_n - k] if per_n else sub
        rows.extend(pick)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--family", choices=["restarts", "options"], required=True)
    ap.add_argument("--dir", type=Path, default=Path("res/main"))
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--sizes", type=str, default="")
    ap.add_argument("--per-n", type=int, default=0,
                    help="0 = todas las instancias del tamano")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--timeout", type=float, default=900.0)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    sizes = {x.strip() for x in args.sizes.split(",") if x.strip()}
    rows = load_instances(args.dir / "instances", args.dir / "certify.csv",
                          sizes, args.per_n)

    if args.family == "restarts":
        configs = [(f"R{r}", dict(restarts=r, orders="1", variant="inf",
                                  repair=1, adaptive=0))
                   for r in (8, 32, 128, 512, 2048)]
    else:
        configs = [
            ("k1", dict(restarts=64, orders="1", variant="inf", repair=1, adaptive=0, max_moves=0)),
            ("k1,2", dict(restarts=64, orders="1,2", variant="inf", repair=1, adaptive=0, max_moves=0)),
            ("k1,2,3", dict(restarts=64, orders="1,2,3", variant="inf", repair=1, adaptive=0, max_moves=0)),
            ("classic", dict(restarts=64, orders="1", variant="classic", repair=1, adaptive=0, max_moves=0)),
            # inf-break con re-muestreo NO termina sin presupuesto (verificado);
            # se le da max_moves = 20000 para que la comparacion sea posible.
            ("inf-break", dict(restarts=64, orders="1", variant="inf-break", repair=1, adaptive=0, max_moves=20000)),
            ("norepair", dict(restarts=64, orders="1", variant="inf", repair=0, adaptive=0, max_moves=0)),
            ("adaptive", dict(restarts=64, orders="1", variant="inf", repair=1, adaptive=1, max_moves=0)),
            ("k1_R256", dict(restarts=256, orders="1", variant="inf", repair=1, adaptive=0, max_moves=0)),
        ]

    out = args.out or Path(f"res/sweep/sweep_{args.family}.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists():
        done = {(r["config"], r["instance"]) for r in csv.DictReader(out.open(encoding="utf-8"))}

    jobs = []
    for cname, c in configs:
        for r in rows:
            if (cname, r["instance"]) in done:
                continue
            jobs.append((cname, c, r))
    print(f"instancias={len(rows)} configs={len(configs)} trabajos={len(jobs)}",
          file=sys.stderr)

    def work(job):
        cname, c, r = job
        p = args.dir / "instances" / r["instance"]
        h = run_hess(p, c["restarts"], args.seed, c["orders"], args.timeout,
                     c["repair"], variant=c["variant"], adaptive=c["adaptive"],
                     max_moves=c.get("max_moves", 0))
        return {"family": args.family, "config": cname, "n": r["n"],
                "instance": r["instance"], "slime_status": r["slime_status"],
                "restarts": c["restarts"], "orders": c["orders"],
                "variant": c["variant"], "repair": c["repair"],
                "adaptive": c["adaptive"], "hess_seed": args.seed,
                "timeout": h["hess_status"] == "TIMEOUT", **h}

    if jobs:
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            results = list(ex.map(work, jobs))
        new = not out.exists()
        with out.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new:
                w.writeheader()
            for r in results:
                w.writerow(r)
        print(f"escritas {len(results)} filas en {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
