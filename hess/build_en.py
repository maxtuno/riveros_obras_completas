#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ensambla HESS_EN.tex (espejo ingles) a partir de las cinco partes.

Las partes viven en hess/_en_p1.tex ... _en_p5.tex y se concatenan en orden.
El script comprueba que el resultado contiene el mismo numero de entornos y
etiquetas que HESS.tex, de modo que el espejo no puede perder secciones,
teoremas, tablas, figuras ni referencias cruzadas.

Uso: python hess/build_en.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = [ROOT / "hess" / f"_en_p{i}.tex" for i in range(1, 6)]
OUT = ROOT / "HESS_EN.tex"
ES = ROOT / "HESS.tex"

ENVS = ["teorema", "lema", "proposicion", "corolario", "definicion",
        "observacion", "proof", "table", "figure", "algorithm",
        "algorithmic", "itemize", "enumerate", "tabular", "verbatim",
        "thebibliography", "align", "equation"]


def count(pat: str, text: str) -> int:
    return len(re.findall(pat, text))


def main() -> int:
    missing = [p for p in PARTS if not p.exists()]
    if missing:
        print("faltan partes:", missing)
        return 1
    text = "".join(p.read_text(encoding="utf-8") for p in PARTS)
    # normaliza finales de linea
    text = text.replace("\r\n", "\n")
    if not text.endswith("\n"):
        text += "\n"
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"escrito {OUT} ({len(text)} bytes, {text.count(chr(10))} lineas)")

    es = ES.read_text(encoding="utf-8")
    fails = []
    for env in ENVS:
        a = count(r"\\begin\{" + env + r"\}", es)
        b = count(r"\\begin\{" + env + r"\}", text)
        if a != b:
            fails.append(f"entorno {env}: es={a} en={b}")
        print(f"  {env:18s} es={a:3d}  en={b:3d}")

    # etiquetas y referencias
    lab_es = set(re.findall(r"\\label\{([^}]*)\}", es))
    lab_en = set(re.findall(r"\\label\{([^}]*)\}", text))
    if lab_es != lab_en:
        fails.append(f"etiquetas: faltan {lab_es - lab_en}, sobran {lab_en - lab_es}")
    refs_es = set(re.findall(r"\\ref\{([^}]*)\}", es))
    refs_en = set(re.findall(r"\\ref\{([^}]*)\}", text))
    if refs_es != refs_en:
        fails.append(f"refs: faltan {refs_es - refs_en}, sobran {refs_en - refs_es}")
    print(f"  etiquetas es={len(lab_es)} en={len(lab_en)}; "
          f"refs es={len(refs_es)} en={len(refs_en)}")

    # citas
    cit_es = set(re.findall(r"\\cite\{([^}]*)\}", es))
    cit_en = set(re.findall(r"\\cite\{([^}]*)\}", text))
    if cit_es != cit_en:
        fails.append(f"citas: faltan {cit_es - cit_en}, sobran {cit_en - cit_es}")

    # bibitems
    b_es = count(r"\\bibitem\{", es)
    b_en = count(r"\\bibitem\{", text)
    if b_es != b_en:
        fails.append(f"bibitems: es={b_es} en={b_en}")

    if fails:
        print("DISCREPANCIAS:")
        for f in fails:
            print("  -", f)
        return 1
    print("build_en: espejo estructural OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
