#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificacion Monte Carlo de la esperanza 7/8 del algoritmo RANDOM.

Para una 3-CNF con m clausulas de ancho 3 sobre variables distintas:
  E[sat(RANDOM)] = m * (1 - 2^-3) = (7/8) m
  E[U]  = 7m - 4 E[sat] = (7/2) m = B + m/2,  con B = 3m.
Se contrasta con 200000 asignaciones uniformes (semilla fija) y se exhibe
un testigo determinista de sat >= (7/8) m (corolario de desaleatorizacion).

Usa el parser de la implementacion de referencia de la raiz (hess_sat.py).

Uso: python random78.py [instancia.cnf ...]
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


hess_py = load(ROOT / "hess_sat.py", "hess_py")

N = 200_000
SEED = 20260101


def clauses_matrix(inst):
    """Devuelve (V, S): V[i,j] = variable (0-based) del literal j de la
    clausula i; S[i,j] = 1 si el literal es positivo.

    El parser de la raiz ya descarta tautologias y deduplica literales: cada
    clausula de inst.cl es una lista de literales distintos, y la instancia
    del banco tiene todas las clausulas de ancho 3."""
    m = len(inst.cl)
    V = np.zeros((m, 3), dtype=np.int32)
    S = np.zeros((m, 3), dtype=np.int8)
    for i, cl in enumerate(inst.cl):
        assert len(cl) == 3, f"clausula {i} de ancho {len(cl)}: se exige ancho 3"
        for j, lit in enumerate(cl):
            V[i, j] = abs(lit) - 1
            S[i, j] = 1 if lit > 0 else 0
    return V, S


def main() -> int:
    files = sys.argv[1:] or [str(HERE / "res" / "cross" / "n0100_s510000.cnf")]
    rng = np.random.default_rng(SEED)
    for f in files:
        path = Path(f)
        cnf = hess_py.parse_file(path)
        V, S = clauses_matrix(cnf)
        m = len(cnf.cl)
        X = rng.integers(0, 2, size=(N, cnf.n), dtype=np.int8)
        lit_true = (X[:, V] == S)                        # (N, m, 3)
        sat = lit_true.any(axis=2).sum(axis=1)           # clausulas satisfechas
        mean = float(sat.mean())
        se = float(sat.std(ddof=1) / np.sqrt(N))
        exact = 7.0 * m / 8.0
        z = (mean - exact) / se
        U = 7 * m - 4 * sat
        print(f"{path.name}: n={cnf.n} m={m}")
        print(f"  E[sat]   medido = {mean:.4f} +/- {se:.4f} (1 ee)   exacto = {exact:.4f}"
              f"   z = {z:+.2f}")
        print(f"  E[sat]/m medido = {mean/m:.6f}   exacto = 0.875000")
        print(f"  E[U]     medido = {U.mean():.4f}   exacto = {3.5*m:.4f}"
              f"   (B = {3*m}, E[U]-B = {U.mean()-3*m:.4f}, exacto = {0.5*m:.4f})")
        mx = int(sat.max())
        print(f"  max sat observado = {mx} >= ceil(7m/8) = {ceil78(m)} : {mx >= ceil78(m)}")
    return 0


def ceil78(m: int) -> int:
    return (7 * m + 7) // 8


if __name__ == "__main__":
    raise SystemExit(main())
