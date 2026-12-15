#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Benchmark HESS-C vs SLIME sobre 3-SAT aleatorio duro (sin modelo plantado).

Pipeline por instancia:
  1. generar 3-SAT uniforme (ancho 3, ratio m/n fijo) con semilla fija;
  2. certificar con SLIME monohilo (--no-hess --parallel off --cdcl):
     la instancia se conserva si SLIME devuelve SAT; el tiempo de esa misma
     ejecucion es la medida de SLIME (no se repite);
  3. ejecutar hess_sat_c sobre las SAT certificadas con R=2048 reinicios;
  4. verificar el modelo devuelto por HESS con un verificador Python
     independiente del codigo C.

Reanudable: si el CSV ya tiene una fila para (instancia, fase) no la repite.

Uso:
  python bench.py --sizes 100,200 --gen 4 --cert-timeout 30 --outdir res/pilot
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gen_instances
from paths import require_exe

SLIME_STAT = re.compile(r"c stats .*?\bsec=([0-9.]+)")
SLIME_KV = re.compile(r"(\w+)=([^\s]+)")
HESS_STAT = re.compile(r"c stat (.*)")
HESS_KV = re.compile(r"(\w+)=([^\s]+)")


# ----------------------------------------------------------------------
# Verificador DIMACS independiente
# ----------------------------------------------------------------------
def parse_cnf(path: Path):
    n = m = None
    clauses = []
    cur = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith("c"):
            continue
        if s.startswith("p"):
            _, _, nn, mm = s.split()
            n, m = int(nn), int(mm)
            continue
        for tok in s.split():
            v = int(tok)
            if v == 0:
                clauses.append(tuple(cur))
                cur = []
            else:
                cur.append(v)
    assert n is not None and len(clauses) == m, (path, n, m, len(clauses))
    return n, clauses


def verify_model(path: Path, model_lits) -> bool:
    n, clauses = parse_cnf(path)
    bits = [0] * n
    for lit in model_lits:
        bits[abs(lit) - 1] = 1 if lit > 0 else 0
    for c in clauses:
        if not any((l > 0 and bits[abs(l) - 1]) or (l < 0 and not bits[abs(l) - 1]) for l in c):
            return False
    return True


# ----------------------------------------------------------------------
# Ejecucion de procesos
# ----------------------------------------------------------------------
def run_cmd(cmd, timeout):
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout or "", p.stderr or "", time.perf_counter() - t0, False
    except subprocess.TimeoutExpired:
        return None, "", "", timeout, True


def run_slime(path: Path, timeout: float) -> dict:
    cmd = ["slime", "--no-hess", "--no-model", "--parallel", "off", "--cdcl",
           "--stats", str(path)]
    rc, out, err, wall, to = run_cmd(cmd, timeout)
    txt = out + err
    status = "TIMEOUT" if to else "UNKNOWN"
    if not to:
        if "s SATISFIABLE" in txt:
            status = "SAT"
        elif "s UNSATISFIABLE" in txt:
            status = "UNSAT"
    sec = SLIME_STAT.search(txt)
    kv = dict(SLIME_KV.findall(txt))
    return {
        "slime_status": status,
        "slime_wall": f"{wall:.6f}",
        "slime_sec": sec.group(1) if sec else "",
        "slime_conflicts": kv.get("conflicts", ""),
    }


def run_hess(path: Path, restarts: int, seed: int, orders: str,
             timeout: float, repair: int = 1, variant: str = "inf",
             walk_flips: int = 0, adaptive: int = 0,
             max_moves: int = 0) -> dict:
    cmd = [require_exe(), str(path), "--restarts", str(restarts),
           "--seed", str(seed), "--orders", orders, "--repair", str(repair),
           "--variant", variant, "--walk-flips", str(walk_flips),
           "--adaptive", str(adaptive), "--max-moves", str(max_moves),
           "--time-limit", f"{timeout:.3f}", "--stats"]
    rc, out, err, wall, to = run_cmd(cmd, timeout + 30)
    status = "TIMEOUT" if to else "UNKNOWN"
    steps = restarts_used = inner = verified = sat = ""
    deficit = best_restart = best_hits = ""
    model = []
    for line in out.splitlines():
        s = line.strip()
        if s.startswith("c stat status="):
            kv = dict(HESS_KV.findall(s))
            status = kv.get("status", status)
            steps = kv.get("steps", "")
            restarts_used = kv.get("restarts_used", "")
            inner = kv.get("time", "")
            verified = kv.get("verified", "")
            sat = kv.get("sat", "")
            deficit = kv.get("deficit", "")
            best_restart = kv.get("best_restart", "")
            best_hits = kv.get("best_hits", "")
        elif s.startswith("v "):
            model = [int(t) for t in s[2:].split() if t != "0"]
        elif s == "s SATISFIABLE" and status == "UNKNOWN":
            status = "SAT"
    ok = ""
    if status == "SAT" and model:
        ok = "1" if verify_model(path, model) else "0"
    return {
        "hess_status": status,
        "hess_verified_c": verified,
        "hess_model_ok": ok,
        "hess_sat": sat,
        "hess_deficit": deficit,
        "hess_steps": steps,
        "hess_restarts_used": restarts_used,
        "hess_best_restart": best_restart,
        "hess_best_hits": best_hits,
        "hess_sec": inner,
        "hess_wall": f"{wall:.6f}",
    }


def load_done(csv_path: Path, key_fields):
    done = set()
    if csv_path.exists():
        with csv_path.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                done.add(tuple(row[k] for k in key_fields))
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sizes", type=str, default="100,200")
    ap.add_argument("--ratio", type=float, default=4.267)
    ap.add_argument("--gen", type=int, default=8, help="instancias generadas por n")
    ap.add_argument("--cert-timeout", type=float, default=60.0)
    ap.add_argument("--hess-timeout", type=float, default=120.0)
    ap.add_argument("--restarts", type=int, default=2048)
    ap.add_argument("--orders", type=str, default="1")
    ap.add_argument("--repair", type=int, default=1)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--outdir", type=Path, default=Path("res"))
    ap.add_argument("--phase", choices=["all", "certify", "hess", "hess-all"],
                    default="all")
    args = ap.parse_args()

    sizes = [int(x) for x in args.sizes.split(",")]
    args.outdir.mkdir(parents=True, exist_ok=True)
    inst_dir = args.outdir / "instances"
    inst_dir.mkdir(exist_ok=True)

    # 1. generacion
    inst_paths = []
    for n in sizes:
        seed0 = 600000 + n * 1000
        for i in range(args.gen):
            seed = seed0 + i
            p = inst_dir / f"r{int(round(args.ratio*1000))}_n{n:04d}_s{seed}.cnf"
            if not p.exists():
                p.write_text(gen_instances.gen(n, args.ratio, seed), encoding="utf-8")
            inst_paths.append((n, seed, p))
    print(f"instancias: {len(inst_paths)}", file=sys.stderr)

    # 2. certificacion SLIME
    cert_csv = args.outdir / "certify.csv"
    fields = ["n", "seed", "instance", "slime_status", "slime_wall",
              "slime_sec", "slime_conflicts"]
    done = {(r["instance"],) for r in csv.DictReader(cert_csv.open(encoding="utf-8"))} \
        if cert_csv.exists() else set()

    todo = [(n, s, p) for (n, s, p) in inst_paths if (p.name,) not in done]
    if args.phase in ("all", "certify") and todo:
        def work_cert(item):
            n, seed, p = item
            r = run_slime(p, args.cert_timeout)
            r.update({"n": n, "seed": seed, "instance": p.name})
            return r
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            results = list(ex.map(work_cert, todo))
        new = not cert_csv.exists()
        with cert_csv.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            if new:
                w.writeheader()
            for r in results:
                w.writerow(r)
        print(f"certificacion: {len(results)} filas", file=sys.stderr)
    elif args.phase in ("all", "certify"):
        print("certificacion: ya estaba", file=sys.stderr)

    if args.phase == "certify":
        return 0

    # 3. HESS sobre SAT certificadas (o sobre todas, en la fase hess-all)
    cert = list(csv.DictReader(cert_csv.open(encoding="utf-8")))
    if args.phase == "hess-all":
        sat_rows = [r for r in cert if r["slime_status"] != "UNSAT"]
        sat_rows = [r for r in sat_rows if Path(inst_dir / r["instance"]).exists()]
        print(f"hess-all: {len(sat_rows)}/{len(cert)} instancias", file=sys.stderr)
    else:
        sat_rows = [r for r in cert if r["slime_status"] == "SAT"]
        print(f"SAT certificadas: {len(sat_rows)}/{len(cert)}", file=sys.stderr)

    hess_csv = args.outdir / "hess.csv"
    hfields = ["n", "seed", "instance", "slime_wall", "slime_sec",
               "slime_conflicts", "restarts", "orders", "hess_seed",
               "hess_status", "hess_verified_c", "hess_model_ok", "hess_sat",
               "hess_steps", "hess_restarts_used", "hess_sec", "hess_wall"]
    hdone = {(r["instance"], r["restarts"], r["orders"], r["hess_seed"])
             for r in csv.DictReader(hess_csv.open(encoding="utf-8"))} \
        if hess_csv.exists() else set()

    todo_h = []
    for r in sat_rows:
        key = (r["instance"], str(args.restarts), args.orders, str(args.seed))
        if key in hdone:
            continue
        p = inst_dir / r["instance"]
        if not p.exists():
            p = Path("pilot") / r["instance"]
        todo_h.append((r, p))

    if todo_h:
        def work_hess(item):
            r, p = item
            h = run_hess(p, args.restarts, args.seed, args.orders,
                         args.hess_timeout, args.repair)
            out = {"n": r["n"], "seed": r["seed"], "instance": r["instance"],
                   "slime_wall": r["slime_wall"], "slime_sec": r["slime_sec"],
                   "slime_conflicts": r["slime_conflicts"],
                   "restarts": args.restarts, "orders": args.orders,
                   "hess_seed": args.seed}
            out.update(h)
            return out
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            results = list(ex.map(work_hess, todo_h))
        new = not hess_csv.exists()
        with hess_csv.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=hfields)
            if new:
                w.writeheader()
            for r in results:
                w.writerow(r)
        print(f"hess: {len(results)} filas", file=sys.stderr)
    else:
        print("hess: ya estaba", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
