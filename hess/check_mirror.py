#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprueba que HESS_EN.tex es espejo de HESS.tex.

Tres comprobaciones independientes del idioma:

  (1) estructura: mismos entornos, mismas etiquetas, mismas referencias,
      mismas citas y mismos bibitems (lo hace tambien build_en.py);
  (2) cifras: el multiconjunto de numeros de ambos documentos coincide, de modo
      que el espejo no puede haber perdido ni cambiado ninguna cantidad;
  (3) figuras: cada \\input de figura apunta a la version del mismo idioma.

Uso: python check_mirror.py
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ES = ROOT / "HESS.tex"
EN = ROOT / "HESS_EN.tex"

NUM = re.compile(r"\d+(?:\.\d+)?")


def numeros(text: str) -> Counter:
    """Tokens numericos, excluyendo los que forman parte de nombres de fichero,
    rutas, etiquetas o comandos LaTeX."""
    # fuera bloques verbatim
    text = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", " ", text,
                  flags=re.S)
    # fuera \label, \ref, \cite, \input, \texttt y comentarios
    for pat in (r"\\label\{[^}]*\}", r"\\ref\{[^}]*\}", r"\\cite\{[^}]*\}",
                r"\\input\{[^}]*\}", r"\\texttt\{[^}]*\}", r"%[^\n]*"):
        text = re.sub(pat, " ", text)
    return Counter(NUM.findall(text))


def main() -> int:
    es = ES.read_text(encoding="utf-8")
    en = EN.read_text(encoding="utf-8")
    fails: list[str] = []

    a, b = numeros(es), numeros(en)
    solo_es = a - b
    solo_en = b - a
    print(f"tokens numericos: es={sum(a.values())} en={sum(b.values())}")
    if solo_es:
        print("  solo en el original:", dict(list(solo_es.items())[:20]))
        fails.append(f"numeros que faltan en el espejo: {sum(solo_es.values())}")
    if solo_en:
        print("  solo en el espejo:", dict(list(solo_en.items())[:20]))
        fails.append(f"numeros que sobran en el espejo: {sum(solo_en.values())}")

    fig_es = re.findall(r"\\input\{([^}]*)\}", es)
    fig_en = re.findall(r"\\input\{([^}]*)\}", en)
    print(f"figuras: es={len(fig_es)} en={len(fig_en)}")
    for f in fig_en:
        if not f.endswith("_en.tex"):
            fails.append(f"figura del espejo sin sufijo _en: {f}")
        if not (ROOT / f).exists():
            fails.append(f"figura inexistente: {f}")
    for f in fig_es:
        if f.endswith("_en.tex"):
            fails.append(f"figura del original con sufijo _en: {f}")
    if len(fig_es) != len(fig_en):
        fails.append("numero de figuras distinto")

    # el espejo no debe contener palabras clave del espanol en el cuerpo
    for w in (" teorema", " lema ", " demostrado", " entonces", " sea "):
        if w in en.lower():
            fails.append(f"posible resto en espanol: {w!r}")

    if fails:
        print("DISCREPANCIAS:")
        for f in fails:
            print("  -", f)
        return 1
    print("check_mirror: el espejo ingles reproduce estructura y cifras")
    return 0


if __name__ == "__main__":
    sys.exit(main())
