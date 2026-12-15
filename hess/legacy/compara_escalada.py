#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comparación slime vs hess_sat con escalera de tiempos por dificultad.

Diseño:
  * Instancias 3-CNF aleatorias cercanas al umbral (alpha configurable).
  * Escalera de tiempos T1,T2,... (p.ej. 60,300,900). Cada nivel se aplica
    solo si el solver no resolvió en el nivel anterior. Cada ejecución es
    desde cero (sin reinicio en caliente); el tiempo anotado es el wall-clock
    del nivel exitoso.
  * Si slime dice UNSAT, no se escala a hess (hess no prueba UNSAT por
    diseño): se registra slime y se continúa con la siguiente instancia.
  * Ventaja de HESS: hess resuelve (SAT) y slime no dentro del presupuesto
    total, o hess resuelve con menor tiempo en la misma instancia.
  * CSV incremental: cada instancia se escribe y sincroniza al terminar, de
    modo que un corte del proceso no pierde resultados previos.

Uso:
  python compara_escalada.py --n 300 --reps 2 --alphas 4.2,4.267,4.3 \
      --ladder 60,300 --out esc_n300.csv
"""
from __future__ import annotations

import argparse
import csv
import subprocess
import sys
import time
from pathlib import Path

from generador_cnf import generate_instance, render_dimacs
from hess_sat import PortfolioConfig, parse_dimacs, portfolio_solve, verify_sat


def run_slime(path: str, tlimit: float):
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            ["slime", path], capture_output=True, text=True, timeout=tlimit
        )
    except subprocess.TimeoutExpired:
        return "TIMEOUT", time.perf_counter() - started
    elapsed = time.perf_counter() - started
    if "s SATISFIABLE" in proc.stdout:
        return "SAT", elapsed
    if "s UNSATISFIABLE" in proc.stdout:
        return "UNSAT", elapsed
    return f"OTRO({proc.returncode})", elapsed


def run_hess(cnf, seed: int, tlimit: float):
    started = time.perf_counter()
    result = portfolio_solve(cnf, PortfolioConfig(seed=seed, time_limit=tlimit))
    elapsed = time.perf_counter() - started
    fp = result.status == "SAT" and not verify_sat(cnf, result.assignment)
    return result.status, elapsed, fp


HEADER = ("n", "alpha", "m", "rep", "seed",
          "slime_status", "slime_t", "slime_nivel",
          "hess_status", "hess_t", "hess_nivel",
          "fp", "ventaja_hess", "nota")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--alphas", type=str, default="4.2,4.267,4.3")
    ap.add_argument("--ladder", type=str, default="60,300",
                    help="tiempos por nivel en segundos, separados por coma")
    ap.add_argument("--seed0", type=int, default=970000)
    ap.add_argument("--out", type=str, default="escalada.csv")
    args = ap.parse_args(argv)

    n = args.n
    alphas = [float(a) for a in args.alphas.split(",")]
    ladder = [float(t) for t in args.ladder.split(",")]
    out = Path(args.out)

    # CSV incremental: escribir cabecera solo si archivo nuevo
    new_file = not out.exists()
    fh = open(out, "a", newline="", encoding="utf-8")
    writer = csv.writer(fh)
    if new_file:
        writer.writerow(HEADER)
        fh.flush()

    print(f"# n={n} reps={args.reps} alphas={alphas} ladder={ladder}s")
    for alpha in alphas:
        m = round(alpha * n)
        for rep in range(args.reps):
            seed = args.seed0 + 1000 * int(alpha * 100) + rep
            inst = generate_instance(n=n, m=m, width_min=3, width_max=3, seed=seed)
            text = render_dimacs(inst)
            path = f"esc_{n}_{int(alpha*1000)}_{rep}.cnf"
            Path(path).write_text(text, encoding="utf-8")
            cnf = parse_dimacs(text)

            slime_status, slime_t, slime_lvl = "PENDIENTE", None, None
            hess_status, hess_t, hess_lvl, fp = "PENDIENTE", None, None, False
            nota = ""

            for lvl, T in enumerate(ladder, start=1):
                # slime primero
                if slime_status in ("PENDIENTE", "TIMEOUT"):
                    st, t = run_slime(path, T)
                    if st == "SAT":
                        slime_status, slime_t, slime_lvl = "SAT", t, T
                    elif st == "UNSAT":
                        slime_status, slime_t, slime_lvl = "UNSAT", t, T
                        nota = "unsat:hess_excluido_por_diseno"
                        break  # no tiene sentido escalar a hess
                    else:
                        slime_status = st  # TIMEOUT u OTRO
                # hess
                if hess_status in ("PENDIENTE", "UNKNOWN") and "unsat" not in nota:
                    hs, ht, hfp = run_hess(cnf, seed, T)
                    fp = fp or hfp
                    if hs == "SAT":
                        hess_status, hess_t, hess_lvl = "SAT", ht, T
                    else:
                        hess_status = hs  # UNKNOWN (timeout o agotado)
                # ¿terminar la escalera?
                slime_done = slime_status in ("SAT", "UNSAT")
                hess_done = hess_status == "SAT"
                if slime_done and (hess_done or "unsat" in nota):
                    break
                if not slime_done and not hess_done and lvl == len(ladder):
                    nota = "abandonada:ningun_solver_resolvio"

            # ventaja de hess:
            ventaja = ""
            if hess_status == "SAT" and slime_status != "SAT":
                ventaja = "hess_resuelve_slime_no"
            elif hess_status == "SAT" and slime_status == "SAT" and hess_t < slime_t:
                ventaja = "hess_mas_rapido"

            row = (n, alpha, m, rep, seed,
                   slime_status, round(slime_t, 3) if slime_t else "",
                   slime_lvl or "",
                   hess_status, round(hess_t, 3) if hess_t else "",
                   hess_lvl or "",
                   int(fp), ventaja, nota)
            writer.writerow(row)
            fh.flush()
            print(f"n={n} alpha={alpha} rep={rep} seed={seed} | "
                  f"slime={slime_status} t={slime_t if slime_t else '-'} lvl={slime_lvl or '-'} | "
                  f"hess={hess_status} t={hess_t if hess_t else '-'} lvl={hess_lvl or '-'} | "
                  f"ventaja={ventaja or '-'} {nota}")

    fh.close()
    print(f"# CSV incremental: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())