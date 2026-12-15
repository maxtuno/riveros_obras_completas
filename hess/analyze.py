#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resumen estadistico del benchmark y volcado CSV agregado por n.

Lee res/main/certify.csv y res/main/hess.csv, une por instancia y produce
  res/main/summary.csv   (una fila por n)
y una tabla Markdown por stdout.

Uso: python analyze.py --dir res/main
"""
from __future__ import annotations

import argparse
import csv
import statistics as st
from pathlib import Path


def q(xs, p):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=Path("res/main"))
    args = ap.parse_args()
    d = args.dir

    cert = list(csv.DictReader((d / "certify.csv").open(encoding="utf-8")))
    hess = list(csv.DictReader((d / "hess.csv").open(encoding="utf-8")))
    slime_time = {r["instance"]: r for r in cert}
    by_n: dict[int, dict] = {}
    for n_str in sorted({r["n"] for r in cert}, key=int):
        n = int(n_str)
        rows_c = [r for r in cert if r["n"] == n_str]
        rows_h = [r for r in hess if r["n"] == n_str]
        gen = len(rows_c)
        sat = [r for r in rows_c if r["slime_status"] == "SAT"]
        unsat = [r for r in rows_c if r["slime_status"] == "UNSAT"]
        to = [r for r in rows_c if r["slime_status"] == "TIMEOUT"]
        solved = [r for r in rows_h if r["hess_status"] == "SAT"]
        slime_t_sat = [float(r["slime_wall"]) for r in sat]
        hess_t_solved = [float(r["hess_wall"]) for r in solved]
        slime_int = [float(r["slime_sec"]) for r in sat if r["slime_sec"]]
        hess_int = [float(r["hess_sec"]) for r in solved if r["hess_sec"]]
        hess_steps = [int(r["hess_steps"]) for r in solved]
        hess_restarts = [int(r["hess_restarts_used"]) for r in solved]
        hess_t_all = [float(r["hess_wall"]) for r in rows_h]
        bad = [r for r in rows_h if r["hess_model_ok"] == "0"]
        by_n[n] = {
            "n": n, "gen": gen, "sat_cert": len(sat), "unsat_cert": len(unsat),
            "cert_timeout": len(to), "hess_runs": len(rows_h),
            "hess_solved": len(solved),
            "coverage": len(solved) / max(1, len(rows_h)),
            "slime_med": st.median(slime_t_sat) if slime_t_sat else float("nan"),
            "slime_q1": q(slime_t_sat, 0.25) if slime_t_sat else float("nan"),
            "slime_q3": q(slime_t_sat, 0.75) if slime_t_sat else float("nan"),
            "hess_med": st.median(hess_t_solved) if hess_t_solved else float("nan"),
            "hess_q1": q(hess_t_solved, 0.25) if hess_t_solved else float("nan"),
            "hess_q3": q(hess_t_solved, 0.75) if hess_t_solved else float("nan"),
            "hess_med_all": st.median(hess_t_all) if hess_t_all else float("nan"),
            "slime_int_med": st.median(slime_int) if slime_int else float("nan"),
            "hess_int_med": st.median(hess_int) if hess_int else float("nan"),
            "steps_med": st.median(hess_steps) if hess_steps else float("nan"),
            "steps_q3": q(hess_steps, 0.75) if hess_steps else float("nan"),
            "restarts_med": st.median(hess_restarts) if hess_restarts else float("nan"),
            "models_bad": len(bad),
            "speedup_med": (st.median(slime_t_sat) / st.median(hess_t_solved))
            if slime_t_sat and hess_t_solved else float("nan"),
        }

    fields = list(next(iter(by_n.values())).keys())
    with (d / "summary.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for n in sorted(by_n):
            w.writerow(by_n[n])

    hdr = ("| n | gen | SAT cert | UNSAT | t.o. | HESS resueltas | cobertura "
           "| SLIME med (s) | HESS med (s) | ratio | pasos med | reinicios med |")
    print(hdr)
    print("|" + "---|" * 12)
    for n in sorted(by_n):
        r = by_n[n]
        print(f"| {n} | {r['gen']} | {r['sat_cert']} | {r['unsat_cert']} | {r['cert_timeout']} "
              f"| {r['hess_solved']}/{r['hess_runs']} | {r['coverage']:.2f} "
              f"| {r['slime_med']:.4f} | {r['hess_med']:.4f} | {r['speedup_med']:.1f}x "
              f"| {r['steps_med']:.0f} | {r['restarts_med']:.0f} |")
    tot_bad = sum(r["models_bad"] for r in by_n.values())
    print(f"\nmodelos invalidos (verificador independiente): {tot_bad}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
