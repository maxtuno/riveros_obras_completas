#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ejecuta SLIME (CDCL, sin HESS) sobre instancias y registra resultado/tiempo.

SLIME se invoca en modo monohilo (--parallel off --no-hess --no-model --stats)
para que la comparacion con hess_sat_c sea homogenea: un proceso C, un hilo.

Uso:
  python slime_run.py pilot/*.cnf --timeout 20 --out pilot_slime.csv
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import sys
import time
from pathlib import Path

SLIME = "slime"
STAT_RE = re.compile(r"c stats .*?\bsec=([0-9.]+)")
STAT_KV = re.compile(r"(\w+)=([^\s]+)")


def run_one(path: Path, timeout: float) -> dict:
    cmd = [SLIME, "--no-hess", "--no-model", "--parallel", "off", "--cdcl", "--stats", str(path)]
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        wall = time.perf_counter() - t0
        out = (p.stdout or "") + (p.stderr or "")
        rc = p.returncode
    except subprocess.TimeoutExpired:
        return {
            "file": path.name, "status": "TIMEOUT", "wall": timeout, "sec": "",
            "rc": "", "conflicts": "", "decisions": "",
        }
    status = "UNKNOWN"
    if "s SATISFIABLE" in out:
        status = "SAT"
    elif "s UNSATISFIABLE" in out:
        status = "UNSAT"
    sec = ""
    m = STAT_RE.search(out)
    if m:
        sec = m.group(1)
    kv = dict(STAT_KV.findall(out))
    return {
        "file": path.name, "status": status, "wall": f"{wall:.6f}", "sec": sec,
        "rc": rc, "conflicts": kv.get("conflicts", ""),
        "decisions": kv.get("decisions", ""),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()
    files = []
    for f in args.files:
        p = Path(f)
        if p.is_dir():
            files.extend(sorted(p.glob("*.cnf")))
        else:
            files.append(p)
    rows = []
    for f in files:
        r = run_one(Path(f), args.timeout)
        rows.append(r)
        print(f"{r['file']:32s} {r['status']:8s} wall={r['wall']} sec={r['sec']} conflicts={r['conflicts']}")
    if args.out:
        with args.out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
