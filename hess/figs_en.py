#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera las figuras en ingles a partir de las espanolas.

Las figuras de figs/fig_*.tex las escriben figs_all.py, figs_restarts.py y
figs_hist.py con las etiquetas en espanol. Este script produce el espejo
ingles figs/fig_*_en.tex sustituyendo solo las cadenas de texto visibles
(etiquetas de eje, leyendas y anotaciones); los datos numericos no se tocan.

Comprueba que cada sustitucion se aplica: si una cadena no aparece, el script
falla, de modo que no puede quedarse desincronizado al cambiar las figuras.

Uso: python figs_en.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# Las figuras viven junto a este script; la ruta es relativa al fichero para
# que el comando funcione tanto desde la raiz del repositorio
# (python hess/figs_en.py) como desde hess/ (python figs_en.py).
FIGS = Path(__file__).resolve().parent / "figs"

REPL = {
    "fig_tiempo.tex": [
        ("ylabel={tiempo mediano de pared (s)}",
         "ylabel={median wall-clock time (s)}"),
        ("SLIME (CDCL, 1 hilo)", "SLIME (CDCL, 1 thread)"),
        ("HESS-C ($R=2048$, orden 1)", "HESS-C ($R=2048$, order 1)"),
        ("censura de la certificación", "certification censoring"),
    ],
    "fig_pasos.tex": [
        ("ylabel={pasos (volteos evaluados)}", "ylabel={steps (evaluated flips)}"),
        ("pasos medianos (HESS-C)", "median steps (HESS-C)"),
        ("ajuste $C n^{3.10}$", "fit $C n^{3.10}$"),
    ],
    "fig_restarts.tex": [
        ("xlabel={$R$ (reinicios)}", "xlabel={$R$ (restarts)}"),
        ("ylabel={probabilidad}", "ylabel={probability}"),
        (r"{$P(\text{modelo}\mid \text{SAT})$}", r"{$P(\text{model}\mid \text{SAT})$}"),
        ("tasa de falsos UNSAT", "false-UNSAT rate"),
    ],
    "fig_extension.tex": [
        ("ylabel={fraccion resuelta}", "ylabel={fraction solved}"),
        ("fraccion con modelo verificado ($R=2048$)",
         "fraction with verified model ($R=2048$)"),
    ],
    "fig_T.tex": [
        ("xlabel={reinicios necesarios $T$ para alcanzar el modelo}",
         "xlabel={restarts needed $T$ to reach the model}"),
        ("ylabel={número de instancias}", "ylabel={number of instances}"),
    ],
}


def main() -> int:
    errors = []
    for name, pairs in REPL.items():
        src = FIGS / name
        if not src.exists():
            errors.append(f"falta {src}")
            continue
        text = src.read_text(encoding="utf-8")
        for old, new in pairs:
            if old not in text:
                errors.append(f"{name}: no aparece la cadena {old!r}")
                continue
            text = text.replace(old, new)
        out = FIGURES_OUT = FIGS / name.replace(".tex", "_en.tex")
        out.write_text(text, encoding="utf-8", newline="\n")
        print(f"escrito {out}")
    if errors:
        print("FALLOS:")
        for e in errors:
            print("  -", e)
        return 1
    print("figs_en: OK (5 figuras en ingles)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
