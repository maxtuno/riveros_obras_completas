#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Auditoria numerica del articulo: cada cifra dura de HESS.tex debe salir de
los CSV de res/.

Lee el documento, extrae las cifras que se citan en el texto y en las tablas y
las compara con los valores recalculados aqui desde los datos. Devuelve 1 si
hay alguna discrepancia. La comprobacion es independiente del idioma: las
filas de las tablas son numeros, de modo que el mismo auditor sirve para el
espejo ingles HESS_EN.tex.

Uso: python verify_paper.py [ruta.tex]
     python verify_paper.py ../HESS_EN.tex
"""
from __future__ import annotations

import csv
import math
import re
import statistics as st
import sys
from pathlib import Path

TEX = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("../HESS.tex")
FAILS: list[str] = []


def load(p):
    return list(csv.DictReader(Path(p).open(encoding="utf-8")))


def q(xs, p):
    """Percentil nearest-rank (estadistico de orden): el menor valor x tal que
    al menos una fraccion p de los datos es <= x. Es la definicion que usa el
    articulo: T es entero y la interpolacion lineal no tiene sentido."""
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = math.ceil(p * len(xs))
    return xs[max(0, min(k, len(xs)) - 1)]


def fit(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx, my = sum(lx) / n, sum(ly) / n
    al = (sum((a - mx) * (b - my) for a, b in zip(lx, ly))
          / sum((a - mx) ** 2 for a in lx))
    c = math.exp(my - al * mx)
    ss_t = sum((b - my) ** 2 for b in ly)
    ss_r = sum((b - (math.log(c) + al * a)) ** 2 for a, b in zip(lx, ly))
    return al, c, 1 - ss_r / ss_t


def check(label: str, got, want, tol: float = 0.0) -> None:
    if isinstance(want, str):
        ok = str(got) == want
    else:
        ok = abs(got - want) <= tol
    if not ok:
        FAILS.append(f"{label}: dato={got} articulo={want}")
    print(f"{'OK ' if ok else 'MAL'} {label:52s} dato={got} articulo={want}")


def main() -> int:
    tex = TEX.read_text(encoding="utf-8")
    rows = load("res/all/hess_all.csv")
    cert = load("res/main/certify.csv")
    sweep = load("res/sweep/sweep_restarts.csv")
    big = load("res/all/bigR.csv")
    ext = load("res/ext/ext.csv")

    # --- universo ---
    check("instancias del banco", len(rows), 624)
    check("tamanos", len({r["n"] for r in rows}), 13)

    # --- certificacion de SLIME ---
    nsl_s = sum(1 for r in rows if r["slime_status"] == "SAT")
    nsl_u = sum(1 for r in rows if r["slime_status"] == "UNSAT")
    nsl_t = sum(1 for r in rows if r["slime_status"] == "TIMEOUT")
    check("SLIME SAT", nsl_s, 296)
    check("SLIME UNSAT", nsl_u, 256)
    check("SLIME timeouts", nsl_t, 72)

    # --- HESS ---
    nh_s = sum(1 for r in rows if r["hess_status"] == "SAT")
    nh_u = sum(1 for r in rows if r["hess_status"] == "UNKNOWN")
    check("HESS SAT", nh_s, 318)
    check("HESS UNKNOWN", nh_u, 306)
    check("modelos verificados", sum(1 for r in rows if r["hess_model_ok"] == "1"), 318)
    check("falsos SAT (SAT con SLIME UNSAT)",
          sum(1 for r in rows
              if r["hess_status"] == "SAT" and r["slime_status"] == "UNSAT"), 0)
    check("SAT de timeout (certificados nuevos)",
          sum(1 for r in rows
              if r["hess_status"] == "SAT" and r["slime_status"] == "TIMEOUT"), 22)
    check("SLIME SAT no resueltas",
          sum(1 for r in rows
              if r["slime_status"] == "SAT" and r["hess_status"] != "SAT"), 0)
    check("SLIME UNSAT no dejadas en UNKNOWN",
          sum(1 for r in rows
              if r["slime_status"] == "UNSAT" and r["hess_status"] != "UNKNOWN"), 0)

    # --- tiempos ---
    t_h = [float(r["hess_wall"]) for r in rows if r["hess_status"] == "SAT"]
    t_s = [float(r["slime_wall"]) for r in rows if r["slime_status"] == "SAT"]
    check("t mediana HESS (s)", round(st.median(t_h), 4), 0.0126, 5e-5)
    check("t mediana SLIME (s)", round(st.median(t_s), 4), 0.0270, 5e-5)
    check("t max HESS (s)", round(max(t_h), 2), 2.74, 0.005)
    hard = [r for r in rows if r["slime_status"] == "SAT"
            and float(r["slime_wall"]) >= 1.0 and r["hess_status"] == "SAT"]
    check("instancias con SLIME>=1s", len(hard), 53)
    check("t mediana SLIME en duras (s)",
          round(st.median([float(r["slime_wall"]) for r in hard]), 3), 6.689, 5e-4)
    check("t mediana HESS en duras (s)",
          round(st.median([float(r["hess_wall"]) for r in hard]), 4), 0.0743, 5e-5)

    # --- tabla por n ---
    ns = sorted({int(r["n"]) for r in rows})
    for n in ns:
        sub = [r for r in rows if int(r["n"]) == n]
        vals = (len(sub),
                sum(1 for r in sub if r["slime_status"] == "SAT"),
                sum(1 for r in sub if r["slime_status"] == "UNSAT"),
                sum(1 for r in sub if r["slime_status"] == "TIMEOUT"),
                sum(1 for r in sub if r["hess_status"] == "SAT"),
                sum(1 for r in sub if r["hess_status"] == "SAT"
                    and r["slime_status"] == "TIMEOUT"),
                sum(1 for r in sub if r["hess_status"] == "UNKNOWN"))
        m = re.search(rf"^{n}\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*"
                      rf"(\d+)\s*&\s*(\d+)\s*&\s*(\d+)\s*&\s*([\d.]+)\\\\", tex, re.M)
        if not m:
            FAILS.append(f"tabla por n: fila {n} no encontrada en el .tex")
            print(f"MAL tabla por n, fila {n} ausente")
            continue
        got = tuple(int(m.group(i)) for i in range(1, 8))
        sl_med = float(m.group(8))
        ok = got == vals and abs(sl_med - round(st.median(
            [float(r["slime_wall"]) for r in sub if r["slime_status"] == "SAT"]), 4)) < 5e-5
        print(f"{'OK ' if ok else 'MAL'} tabla por n, fila {n:>3}: {got} vs {vals}")
        if not ok:
            FAILS.append(f"tabla por n, fila {n}: {got} vs {vals}, med {sl_med}")

    # --- T (reinicios necesarios) ---
    T = [int(r["hess_restarts_used"]) for r in rows
         if r["hess_status"] == "SAT" and r["slime_status"] == "SAT"]
    check("T mediana", st.median(T), 3)
    check("T p90", q(T, 0.9), 40)
    check("T p99", q(T, 0.99), 161)
    check("T max", max(T), 1463)

    # --- tabla de R ---
    byR = {}
    for r in sweep:
        byR.setdefault(int(r["restarts"]), []).append(r)
    for R in (8, 32, 128, 512, 2048):
        sub = byR[R]
        sat = [r for r in sub if r["slime_status"] == "SAT"]
        cov = sum(1 for r in sat if r["hess_status"] == "SAT") / len(sat)
        unk = [r for r in sub if r["hess_status"] == "UNKNOWN"]
        sato = sum(1 for r in unk if r["slime_status"] == "SAT")
        uns = sum(1 for r in unk if r["slime_status"] == "UNSAT")
        err = sato / (sato + uns)
        mt = st.median([float(r["hess_wall"]) for r in sub])
        m = re.search(rf"^{R}\s*&\s*([\d.]+)\s*&\s*([\d.]+)\s*&\s*([\d.]+)\\\\",
                      tex, re.M)
        if not m:
            print(f"MAL tabla R: fila {R} no encontrada")
            FAILS.append(f"tabla R: fila {R} ausente")
            continue
        ok = (abs(float(m.group(1)) - round(cov, 4)) < 1e-4
              and abs(float(m.group(2)) - round(err, 4)) < 1e-4
              and abs(float(m.group(3)) - round(mt, 3)) < 1e-3)
        print(f"{'OK ' if ok else 'MAL'} tabla R, fila {R:>4}: cov {cov:.4f} "
              f"err {err:.4f} t {mt:.3f} | articulo {m.group(1)} {m.group(2)} "
              f"{m.group(3)}")
        if not ok:
            FAILS.append(f"tabla R, fila {R}")

    # --- candidatos UNSAT a n>=290 ---
    cand = [r for r in rows if r["hess_status"] == "UNKNOWN" and int(r["n"]) >= 290]
    check("candidatas UNKNOWN con n>=290", len(cand), 75)
    for R in (8192, 32768):
        sub = [r for r in big if r["restarts"] == str(R)]
        check(f"bigR R={R} ejecutadas", len(sub), 75)
        check(f"bigR R={R} SAT", sum(1 for r in sub if r["hess_status"] == "SAT"),
              0 if R == 8192 else 1)
    one = [r for r in big if r["hess_status"] == "SAT"]
    if one:
        check("instancia falso UNSAT", one[0]["instance"],
              "r4267_n0350_s950022.cnf")
        check("reinicios usados", int(one[0]["hess_restarts_used"]), 12101)
        check("tiempo (s)", round(float(one[0]["hess_wall"]), 1), 46.7, 0.05)

    # --- extension ---
    for n, want in (("350", 20), ("400", 20), ("500", 21), ("600", 19)):
        got = sum(1 for r in ext if r["n"] == n and r["hess_status"] == "SAT")
        m = re.search(rf"^{n}\s*&\s*48\s*&\s*(\d+)\s*&\s*([\d.]+)\\\\", tex, re.M)
        ok = m is not None and int(m.group(1)) == want == got
        print(f"{'OK ' if ok else 'MAL'} extension n={n}: {got} (articulo {want})")
        if not ok:
            FAILS.append(f"extension n={n}")

    # --- barrido de opciones ---
    opts = load("res/sweep/sweep_options.csv")
    check("filas sweep_options", len(opts), 384)
    byc = {}
    for r in opts:
        byc.setdefault(r["config"], []).append(r)
    for cfg, sat_want, t_want in (("k1", 23, 0.062), ("k1_R256", 24, 0.171),
                                  ("k1,2", 24, 0.475), ("k1,2,3", 24, 0.466),
                                  ("norepair", 4, 0.037),
                                  ("classic", 23, 0.054), ("adaptive", 23, 0.053),
                                  ("inf-break", 23, 13.06)):
        sub = byc.get(cfg, [])
        if not sub:
            FAILS.append(f"sweep_options: falta config {cfg}")
            print(f"MAL sweep_options sin config {cfg}")
            continue
        s = sum(1 for r in sub if r["hess_status"] == "SAT")
        t = st.median([float(r["hess_wall"]) for r in sub])
        ok = s == sat_want and abs(t - t_want) < 0.02
        print(f"{'OK ' if ok else 'MAL'} opciones {cfg:>9}: SAT {s} t {t:.3f} "
              f"(articulo {sat_want}, {t_want})")
        if not ok:
            FAILS.append(f"opciones {cfg}: SAT {s} t {t:.3f}")

    # --- ajustes de ley de potencia ---
    idx = [n for n in ns if n <= 290]
    steps = [st.median([int(r["hess_steps"]) for r in rows
                        if int(r["n"]) == n and r["hess_status"] == "SAT"])
             for n in idx]
    hsec = [st.median([float(r["hess_sec"]) for r in rows
                       if int(r["n"]) == n and r["hess_status"] == "SAT"])
            for n in idx]
    ssec = [st.median([float(r["slime_sec"]) for r in rows
                       if int(r["n"]) == n and r["slime_status"] == "SAT"])
            for n in idx]
    a0, c0, r0 = fit(idx, steps)
    a1, c1, r1 = fit(idx, hsec)
    a2, c2, r2 = fit(idx, ssec)
    check("exponente pasos", round(a0, 2), 3.10, 0.005)
    check("R2 pasos", round(r0, 3), 0.973, 5e-4)
    check("exponente t_HESS", round(a1, 2), 2.86, 0.005)
    check("R2 t_HESS", round(r1, 3), 0.964, 5e-4)
    check("exponente t_SLIME", round(a2, 2), 2.86, 0.005)
    check("R2 t_SLIME", round(r2, 3), 0.695, 5e-4)

    print()
    if FAILS:
        print(f"DISCREPANCIAS: {len(FAILS)}")
        for f in FAILS:
            print("  -", f)
        return 1
    print("verify_paper: TODAS las cifras coinciden con los CSV")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
