#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Matriz de confusion HESS-C vs SLIME sobre todas las instancias.

Lee res/all/hess_all.csv (una fila por instancia, R=2048, sin presupuesto de
reloj) y produce la tabla de contingencia (HESS x SLIME), comprueba las dos
propiedades del contrato:

  P1  HESS=SAT  =>  el modelo verifica la CNF (verificador Python) y, por
                    tanto, la instancia es SAT; nunca HESS=SAT con SLIME=UNSAT.
  P2  HESS=UNKNOWN  <=>  SLIME=UNSAT   (en las certificadas por SLIME).

Uso: python confusion.py [--csv res/all/hess_all.csv]
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", type=Path, default=Path("res/all/hess_all.csv"))
    args = ap.parse_args()
    rows = list(csv.DictReader(args.csv.open(encoding="utf-8")))
    print(f"instancias: {len(rows)}   restarts={rows[0]['restarts']}  "
          f"hess_seed={rows[0]['hess_seed']}")

    tab = Counter((r["hess_status"], r["slime_status"]) for r in rows)
    sl = ["SAT", "UNSAT", "TIMEOUT"]
    he = ["SAT", "UNKNOWN", "TIMEOUT"]
    print("\nmatriz de confusion (filas HESS, columnas SLIME):")
    print("| HESS \\ SLIME | " + " | ".join(sl) + " |")
    print("|---|" + "---|" * len(sl))
    for h in he:
        if not any(tab[(h, s)] for s in sl):
            continue
        print(f"| {h} | " + " | ".join(str(tab[(h, s)]) for s in sl) + " |")

    # P1: ningun SAT falso
    false_sat = [r for r in rows if r["hess_status"] == "SAT"
                 and r["slime_status"] == "UNSAT"]
    bad_models = [r for r in rows if r["hess_status"] == "SAT"
                  and r["hess_model_ok"] != "1"]
    print(f"\nP1  HESS=SAT con SLIME=UNSAT: {len(false_sat)}")
    print(f"    HESS=SAT con modelo no verificado: {len(bad_models)}")
    print(f"    HESS=SAT con modelo verificado: "
          f"{sum(1 for r in rows if r['hess_status'] == 'SAT' and r['hess_model_ok'] == '1')}"
          f"/{sum(1 for r in rows if r['hess_status'] == 'SAT')}")

    # P2: UNKNOWN <=> UNSAT (sobre las SLIME-certified)
    sat_sl = [r for r in rows if r["slime_status"] == "SAT"]
    uns_sl = [r for r in rows if r["slime_status"] == "UNSAT"]
    miss_sat = [r for r in sat_sl if r["hess_status"] != "SAT"]
    hit_uns = [r for r in uns_sl if r["hess_status"] == "SAT"]
    print(f"\nP2  SLIME=SAT -> HESS=SAT: {len(sat_sl)-len(miss_sat)}/{len(sat_sl)}"
          f"   (fallos: {len(miss_sat)})")
    print(f"    SLIME=UNSAT -> HESS=UNKNOWN: "
          f"{sum(1 for r in uns_sl if r['hess_status'] == 'UNKNOWN')}/{len(uns_sl)}")
    if miss_sat:
        print("    instancias SAT no resueltas por HESS:")
        for r in miss_sat[:20]:
            print(f"      {r['instance']} sat={r['hess_sat']} "
                  f"steps={r['hess_steps']} ru={r['hess_restarts_used']}")

    # cobertura de los timeouts de SLIME
    to = [r for r in rows if r["slime_status"] == "TIMEOUT"]
    to_sat = [r for r in to if r["hess_status"] == "SAT"]
    print(f"\nSLIME agoto el tope de 60 s en {len(to)} instancias; "
          f"HESS las resuelve {len(to_sat)}/{len(to)} con modelo verificado "
          f"({len(to_sat)/max(1,len(to)):.2%})")
    print(f"    y las deja en UNKNOWN en {len(to)-len(to_sat)}")

    # desglose por n
    print("\npor n (HESS SAT / SLIME SAT / SLIME UNSAT / SLIME t.o. / HESS->SAT en t.o.):")
    ns = sorted({int(r["n"]) for r in rows})
    print("| n | HESS SAT | SLIME SAT | SLIME UNSAT | SLIME t.o. | SAT de t.o. |")
    print("|---|---|---|---|---|---|")
    for n in ns:
        sub = [r for r in rows if int(r["n"]) == n]
        hs = sum(1 for r in sub if r["hess_status"] == "SAT")
        ss = sum(1 for r in sub if r["slime_status"] == "SAT")
        su = sum(1 for r in sub if r["slime_status"] == "UNSAT")
        st = sum(1 for r in sub if r["slime_status"] == "TIMEOUT")
        sts = sum(1 for r in sub if r["slime_status"] == "TIMEOUT"
                  and r["hess_status"] == "SAT")
        print(f"| {n} | {hs} | {ss} | {su} | {st} | {sts} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
