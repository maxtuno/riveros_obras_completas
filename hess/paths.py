#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rutas compartidas del banco HESS.

La carpeta hess/ contiene los scripts, los datos y las figuras. Las dos
implementaciones de referencia viven en la carpeta principal del repositorio
(hess_sat.c y hess_sat.py), y el binario compilado se deja en la raiz:

    gcc -O2 -std=c11 -Wall -Wextra -o hess_sat_c.exe hess_sat.c

Este modulo resuelve las rutas sea cual sea el directorio de trabajo, de modo
que los scripts del banco pueden ejecutarse desde hess/ o desde la raiz.
"""
from __future__ import annotations

import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../hess
ROOT = HERE.parent                              # carpeta principal

#: instalacion anterior de la implementacion optimizada auditada
LEGACY = HERE / "legacy"

#: datos, figuras e instancias
RES = HERE / "res"
FIGS = HERE / "figs"


def hess_exe() -> str:
    """Ruta al binario hess_sat_c.exe (variable de entorno HESS_EXE, cwd,
    hess/ o carpeta principal, en ese orden)."""
    import os

    env = os.environ.get("HESS_EXE")
    if env and Path(env).exists():
        return env
    for cand in (Path("hess_sat_c.exe"), HERE / "hess_sat_c.exe",
                 ROOT / "hess_sat_c.exe"):
        if cand.exists():
            return str(cand)
    found = shutil.which("hess_sat_c.exe")
    return found or "hess_sat_c.exe"


def hess_py() -> Path:
    """Espejo en Python de la implementacion de referencia (raiz)."""
    return ROOT / "hess_sat.py"


def legacy_py() -> Path:
    """Variante optimizada auditada anterior."""
    return LEGACY / "hess_sat.py"


def require_exe() -> str:
    """hess_exe() con mensaje de error si el binario no esta compilado."""
    exe = hess_exe()
    if not Path(exe).exists() and shutil.which(exe) is None:
        raise SystemExit(
            "falta hess_sat_c.exe: ejecutese desde la carpeta principal\n"
            "  gcc -O2 -std=c11 -Wall -Wextra -o hess_sat_c.exe hess_sat.c")
    return exe


if __name__ == "__main__":
    print("HERE  =", HERE)
    print("ROOT  =", ROOT)
    print("EXE   =", hess_exe())
    print("PY    =", hess_py(), hess_py().exists())
    print("LEGACY=", legacy_py(), legacy_py().exists())
