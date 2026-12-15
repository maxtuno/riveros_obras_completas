#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figura: cobertura y tasa de error del detector en funcion de R."""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from plots import plot_svg  # reutiliza el generador SVG

OUT = Path("figs")
OUT.mkdir(exist_ok=True)


def main() -> int:
    rows = list(csv.DictReader(open("res/sweep/sweep_restarts.csv", encoding="utf-8")))
    byR = defaultdict(list)
    for r in rows:
        byR[int(r["restarts"])].append(r)
    Rs, cov, err = [], [], []
    for R in sorted(byR):
        sub = byR[R]
        sat = [r for r in sub if r["slime_status"] == "SAT"]
        ok = sum(1 for r in sat if r["hess_status"] == "SAT")
        unk = [r for r in sub if r["hess_status"] == "UNKNOWN"]
        sato = sum(1 for r in unk if r["slime_status"] == "SAT")
        uns = sum(1 for r in unk if r["slime_status"] == "UNSAT")
        Rs.append(R)
        cov.append(ok / len(sat))
        err.append((sato / (sato + uns)) if (sato + uns) else 0.0)
        print(f"R={R:5d} cobertura={cov[-1]:.4f} falsos_unsat={err[-1]:.4f}")

    plot_svg(OUT / "fig_restarts.svg",
             [dict(name="P(modelo | SAT)", xs=Rs, ys=cov, color="#1f6fb2"),
              dict(name="falsos UNSAT del detector", xs=Rs, ys=err, color="#c0392b")],
             "R (reinicios)", "probabilidad", "Cobertura y error del detector vs R "
             "(624 instancias)", logy=False, xlog=True)

    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.44\linewidth,",
             r"  xlabel={$R$ (reinicios)}, ylabel={probabilidad},",
             r"  xmode=log, grid=both, legend pos=south west, legend cell align=left,",
             r"  tick label style={font=\small}, label style={font=\small},",
             r"  ymin=0, ymax=1.05]"]
    for name, ys, col, mk in (("$P(\\text{modelo}\\mid \\text{SAT})$", cov,
                               "blue!70!black", "*"),
                              ("tasa de falsos UNSAT", err, "red!70!black",
                               "square*")):
        coords = " ".join(f"({r},{y:.4f})" for r, y in zip(Rs, ys))
        lines.append(rf"\addplot+[mark={mk}, thick, color={{{col}}}] "
                     rf"coordinates {{{coords}}};")
        lines.append(rf"\addlegendentry{{{name}}}")
    lines += [r"\end{axis}", r"\end{tikzpicture}"]
    (OUT / "fig_restarts.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
