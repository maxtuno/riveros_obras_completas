#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprueba que la variante inf-break con re-muestreo y SIN presupuesto no
termina (Lema 5.9 del articulo: cada epoca consta de un movimiento).

Se ejecuta hess_sat.py en un subproceso con tope de 10 s. Si termina, el
test falla: significaria que la variante ha dejado de ser degenerada o que el
presupuesto se esta aplicando por defecto.

Uso: python test_infbreak.py [ruta.cnf]
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = r"""
import importlib.util, sys
spec = importlib.util.spec_from_file_location("hess_py", r"%s")
m = importlib.util.module_from_spec(spec); sys.modules["hess_py"] = m
spec.loader.exec_module(m)
inst = m.parse_file(r"%s")
cfg = m.Config(orders=(1,), restarts=1, seed=1, variant=m.VAR_INF_BREAK,
               max_moves=0, use_repair=True)
r = m.solve(inst, cfg)
print("termino pasos=", r.steps)
"""


def pick_unsat() -> Path | None:
    """Primera instancia UNSAT certificada por SLIME (nunca se resuelve, de
    modo que el unico modo de terminar seria el presupuesto)."""
    import csv
    from paths import RES
    cert = RES / "main" / "certify.csv"
    if not cert.exists():
        return None
    for row in csv.DictReader(cert.open(encoding="utf-8")):
        if row["slime_status"] == "UNSAT":
            return RES / "main" / "instances" / row["instance"]
    return None


def main() -> int:
    if len(sys.argv) > 1:
        cnf = Path(sys.argv[1])
    else:
        cnf = pick_unsat() or (Path(__file__).resolve().parent
                               / "res" / "equiv" / "eq_n0012_s1.cnf")
    if not cnf.exists():
        print(f"falta la instancia {cnf}")
        return 2
    print(f"instancia: {cnf}")
    root = Path(__file__).resolve().parent.parent
    code = SCRIPT % (str(root / "hess_sat.py"), str(cnf))
    try:
        p = subprocess.run([sys.executable, "-c", code], capture_output=True,
                           text=True, timeout=10)
        print("termino con codigo", p.returncode, p.stdout[-200:])
        print("[FALLO] inf-break sin presupuesto termino: revisar el Lema 5.9")
        return 1
    except subprocess.TimeoutExpired:
        print("[OK] inf-break con re-muestreo y max_moves=0 no termina en 10 s")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
