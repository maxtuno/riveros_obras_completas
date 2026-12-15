#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generador de instancias 3-SAT aleatorias uniformes (sin modelo plantado).

Cada clausula tiene exactamente 3 literales sobre 3 variables distintas con
signos uniformes e independientes. El cociente m/n se fija por parametro.
No hay modelo plantado: la satisfacibilidad se decide externamente (SLIME).

Uso:
  python gen_instances.py --n 200 --ratio 4.267 --count 10 --seed0 700000 \
      --out instances

Escribe DIMACS con comentarios 'c seed', 'c ratio', 'c generator'.
"""
from __future__ import annotations

import argparse
import random
from pathlib import Path


def gen(n: int, ratio: float, seed: int) -> str:
    m = int(round(ratio * n))
    rng = random.Random(seed)
    lines = [
        "c generador: gen_instances.py (3-SAT uniforme, sin modelo plantado)",
        f"c seed {seed}",
        f"c ratio {ratio:.6f}",
        f"c n {n}",
        f"c m {m}",
        f"p cnf {n} {m}",
    ]
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), 3)
        lits = [v if rng.getrandbits(1) else -v for v in vs]
        lines.append(" ".join(str(x) for x in sorted(lits, key=lambda x: (abs(x), x))) + " 0")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--ratio", type=float, default=4.267)
    ap.add_argument("--count", type=int, default=10)
    ap.add_argument("--seed0", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path("instances"))
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for i in range(args.count):
        seed = args.seed0 + i
        path = args.out / f"r{int(round(args.ratio * 1000))}_n{args.n:04d}_s{seed}.cnf"
        path.write_text(gen(args.n, args.ratio, seed), encoding="utf-8")
    print(f"escritas {args.count} instancias en {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
