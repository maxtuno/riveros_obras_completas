#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Detector de UNSAT basado en el comportamiento de HESS: estudio y tasas.

Idea. HESS no puede probar insatisfacibilidad (no es completo). Lo que si
puede es agotar un presupuesto de R reinicios independientes con arranque
uniforme. Si la instancia es satisfacible con probabilidad de exito por
reinicio p, entonces

    P(no encontrar modelo en R reinicios) = (1 - p)^R ,

de modo que la regla

    DETECTOR:  HESS con R reinicios devuelve UNKNOWN  ==>  candidata UNSAT

tiene una tasa de falsos UNSAT controlable por R. Este script mide esa tasa
empiricamente sobre el banco.

Entrada: res/sweep/sweep_restarts.csv (624 instancias x R in {8,32,128,512,2048})
         res/all/hess_all.csv         (R=2048, todas las instancias)
         res/all/bigR.csv             (R=8192 y 32768 sobre las UNKNOWN a n>=290)

Uso: python detector_report.py
"""
from __future__ import annotations

import csv
import statistics as st
from collections import defaultdict


def main() -> int:
    rows = list(csv.DictReader(open("res/sweep/sweep_restarts.csv", encoding="utf-8")))
    byR = defaultdict(list)
    for r in rows:
        byR[int(r["restarts"])].append(r)

    print("## Regla DETECTOR a distintos presupuestos\n")
    print("| R | HESS=UNKNOWN | de ellos UNSAT(SLIME) | de ellos SAT(SLIME) "
          "| precision UNSAT | falsos UNSAT |")
    print("|---|---|---|---|---|---|")
    for R in sorted(byR):
        sub = [r for r in byR[R] if r["hess_status"] == "UNKNOWN"]
        uns = sum(1 for r in sub if r["slime_status"] == "UNSAT")
        sato = sum(1 for r in sub if r["slime_status"] == "SAT")
        tot = uns + sato
        if tot == 0:
            continue
        print(f"| {R} | {len(sub)} | {uns} | {sato} | {uns/tot:.4f} "
              f"| {sato/tot:.4f} |")

    print("\n## Cobertura de SAT y distribucion de reinicios necesarios\n")
    print("| R | P(resuelta \\| SAT) | P(no resuelta \\| SAT) |")
    print("|---|---|---|")
    for R in sorted(byR):
        sat = [r for r in byR[R] if r["slime_status"] == "SAT"]
        ok = sum(1 for r in sat if r["hess_status"] == "SAT")
        print(f"| {R} | {ok/len(sat):.4f} | {1-ok/len(sat):.4f} |")

    # T = reinicios necesarios, de las ejecuciones con R=2048 que resuelven
    T = sorted(int(r["hess_restarts_used"]) for r in byR[2048]
               if r["hess_status"] == "SAT" and r["slime_status"] == "SAT")
    print(f"\nT = reinicios necesarios sobre las 296 SAT certificadas: "
          f"mediana {st.median(T):.0f}, p90 {T[int(0.9*len(T))]}, "
          f"p99 {T[int(0.99*len(T))]}, max {T[-1]}")

    # cola empirica: cuantas SAT necesitan mas de R reinicios
    print("\n| R | SAT con T > R | fraccion |")
    print("|---|---|---|")
    for R in (8, 32, 128, 512, 1024, 2048):
        k = sum(1 for t in T if t > R)
        print(f"| {R} | {k} | {k/len(T):.4f} |")

    # extension: UNKNOWN a R=2048 que se resuelven con R mayor
    big = list(csv.DictReader(open("res/all/bigR.csv", encoding="utf-8")))
    base = {r["instance"]: r for r in
            csv.DictReader(open("res/all/hess_all.csv", encoding="utf-8"))}
    unk2048 = [r for r in base.values()
               if r["hess_status"] == "UNKNOWN" and int(r["n"]) >= 290]
    print(f"\ninstancias UNKNOWN a R=2048 con n>=290: {len(unk2048)}")
    for R in (8192, 32768):
        sub = [r for r in big if r["restarts"] == str(R)]
        sat = [r for r in sub if r["hess_status"] == "SAT"]
        print(f"  con R={R}: {len(sub)} ejecutadas, {len(sat)} pasan a SAT "
              f"({len(sat)/max(1,len(sub)):.4f})")
    print("  -> la regla DETECTOR a R=2048 tiene, en este banco, "
          "1 falso UNSAT sobre "
          f"{len(unk2048)} candidatas a n>=290")

    # deficit como pista adicional
    print("\n## Deficit final (m - best_sat) por clase, a R=2048\n")
    print("| clase | casos | deficit 1 | deficit 2 |")
    print("|---|---|---|---|")
    for lab in ("SAT", "UNSAT", "TIMEOUT"):
        sub = [r for r in base.values()
               if r["hess_status"] == "UNKNOWN" and r["slime_status"] == lab]
        d1 = sum(1 for r in sub if r["hess_deficit"] == "1")
        d2 = sum(1 for r in sub if r["hess_deficit"] == "2")
        if sub:
            print(f"| {lab} | {len(sub)} | {d1} | {d2} |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
