#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprueba que TENSOR_EPISTEMIC_GEOMETRY_FUNDAMENTALS.tex es espejo de
GEOMETRIA_EPISTEMICA_TENSORIAL_FUNDAMENTOS.tex, y que ninguno menciona
versiones anteriores.

Comprobaciones independientes del idioma:
  (1) mismos entornos, etiquetas, referencias y citas;
  (2) mismo multiconjunto de tokens numericos;
  (3) ausencia de marcas de version anterior (v1, borrador, draft, erratum).

Uso: python verificacion/check_get_mirror.py
"""
from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ES = ROOT / "GEOMETRIA_EPISTEMICA_TENSORIAL_FUNDAMENTOS.tex"
EN = ROOT / "TENSOR_EPISTEMIC_GEOMETRY_FUNDAMENTALS.tex"

ENVS = ["supuesto", "definicion", "ejemplo", "teorema", "corolario",
        "proposicion", "lema", "observacion", "conjetura", "proof",
        "table", "tabular", "itemize", "enumerate", "description",
        "verbatim", "thebibliography", "equation", "align"]
NUM = re.compile(r"\d+(?:\.\d+)?")


def nums(text: str) -> Counter:
    """Tokens numericos del contenido.

    Se descartan comentarios, etiquetas, referencias, citas, \\texttt y los
    parametros de composicion tipografica (\\tolerance=NNNN), que no son
    cantidades del documento: el espanol usa dos grupos \\begingroup de
    tolerancia mas que el ingles, diferencia de maquetacion sin contenido.
    """
    text = re.sub(r"\\begin\{verbatim\}.*?\\end\{verbatim\}", " ", text, flags=re.S)
    for pat in (r"\\label\{[^}]*\}", r"\\ref\{[^}]*\}", r"\\cite(\[[^\]]*\])?\{[^}]*\}",
                r"\\texttt\{[^}]*\}", r"\\tolerance=\d+", r"%[^\n]*"):
        text = re.sub(pat, " ", text)
    return Counter(NUM.findall(text))


def main() -> int:
    es = ES.read_text(encoding="utf-8")
    en = EN.read_text(encoding="utf-8")
    fails = []

    for env in ENVS:
        a = len(re.findall(r"\\begin\{" + env + r"\}", es))
        b = len(re.findall(r"\\begin\{" + env + r"\}", en))
        if a != b:
            fails.append(f"entorno {env}: es={a} en={b}")
    la = set(re.findall(r"\\label\{([^}]*)\}", es))
    lb = set(re.findall(r"\\label\{([^}]*)\}", en))
    if la != lb:
        fails.append(f"etiquetas: solo es={la - lb} solo en={lb - la}")
    ra = set(re.findall(r"\\ref\{([^}]*)\}", es))
    rb = set(re.findall(r"\\ref\{([^}]*)\}", en))
    if ra != rb:
        fails.append(f"refs: solo es={ra - rb} solo en={rb - ra}")
    ca = set(re.findall(r"\\cite\{([^}]*)\}", es))
    cb = set(re.findall(r"\\cite\{([^}]*)\}", en))
    if ca != cb:
        fails.append(f"citas: solo es={ca - cb} solo en={cb - ca}")

    na, nb = nums(es), nums(en)
    print(f"tokens numericos: es={sum(na.values())} en={sum(nb.values())}")
    if na - nb:
        fails.append(f"numeros solo en ES: {dict(list((na - nb).items())[:12])}")
    if nb - na:
        fails.append(f"numeros solo en EN: {dict(list((nb - na).items())[:12])}")

    for name, t in (("ES", es), ("EN", en)):
        low = t.lower()
        for w in ("v1", "borrador", "draft", "errat", "consolidad", "consolidat",
                  "versi\\'on anterior", "previous version"):
            if re.search(r"(?<![a-z])" + re.escape(w), low):
                fails.append(f"{name}: resto {w!r}")

    print(f"entornos/etiquetas: {len(la)} etiquetas, {len(ra)} refs, {len(ca)} citas")
    if fails:
        print("DISCREPANCIAS:")
        for f in fails:
            print("  -", f)
        return 1
    print("check_get_mirror: espejo y limpieza OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
