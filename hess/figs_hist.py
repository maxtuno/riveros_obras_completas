#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figura: distribucion de T = reinicios necesarios hasta el modelo.

Datos: res/all/hess_all.csv, filas con hess_status=SAT y slime_status=SAT
(las 296 instancias satisfacibles certificadas por SLIME), campo
hess_restarts_used.

Produce figs/fig_T.tex (pgfplots, ybar) y figs/fig_T.svg.

Uso: python figs_hist.py
"""
from __future__ import annotations

import csv
import statistics as st
from pathlib import Path

OUT = Path("figs")
OUT.mkdir(exist_ok=True)

BINS = [(1, 1), (2, 2), (3, 3), (4, 4), (5, 8), (9, 16), (17, 32),
        (33, 64), (65, 128), (129, 256), (257, 512), (513, 1024),
        (1025, 2048)]


def label(a: int, b: int) -> str:
    return str(a) if a == b else f"{a}-{b}"


def hist(T: list[int]) -> list[tuple[str, int]]:
    counts = []
    for a, b in BINS:
        c = sum(1 for t in T if a <= t <= b)
        counts.append((label(a, b), c))
    return counts


def svg_bars(path: Path, counts: list[tuple[str, int]],
             title: str, xlabel: str, ylabel: str) -> None:
    w, h, ml, mr, mt, mb = 760, 460, 80, 30, 40, 90
    pw, ph = w - ml - mr, h - mt - mb
    ymax = max(c for _, c in counts) or 1
    bw = pw / len(counts)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" '
             f'height="{h}" viewBox="0 0 {w} {h}">',
             f'<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{w/2:.0f}" y="22" text-anchor="middle" '
             f'font-family="sans-serif" font-size="13">{title}</text>']
    # rejilla y
    steps = 5
    for k in range(steps + 1):
        v = ymax * k / steps
        y = mt + ph - ph * k / steps
        parts.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{ml+pw}" y2="{y:.1f}" '
                     f'stroke="#dddddd" stroke-width="1"/>')
        parts.append(f'<text x="{ml-8}" y="{y+4:.1f}" text-anchor="end" '
                     f'font-family="sans-serif" font-size="11">{v:.0f}</text>')
    # barras
    for i, (lab, c) in enumerate(counts):
        x = ml + i * bw + bw * 0.12
        bh = ph * c / ymax
        y = mt + ph - bh
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw*0.76:.1f}" '
                     f'height="{bh:.1f}" fill="#1f6fb2"/>')
        if c:
            parts.append(f'<text x="{x+bw*0.38:.1f}" y="{y-4:.1f}" '
                         f'text-anchor="middle" font-family="sans-serif" '
                         f'font-size="10" fill="#333">{c}</text>')
        parts.append(f'<text x="{ml + i*bw + bw/2:.1f}" y="{mt+ph+14:.1f}" '
                     f'text-anchor="end" font-family="sans-serif" font-size="10" '
                     f'transform="rotate(-45 {ml + i*bw + bw/2:.1f} {mt+ph+14:.1f})">'
                     f'{lab}</text>')
    parts.append(f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" '
                 f'stroke="#333" stroke-width="1.2"/>')
    parts.append(f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt+ph}" '
                 f'stroke="#333" stroke-width="1.2"/>')
    parts.append(f'<text x="{ml+pw/2:.0f}" y="{h-8}" text-anchor="middle" '
                 f'font-family="sans-serif" font-size="12">{xlabel}</text>')
    parts.append(f'<text x="18" y="{mt+ph/2:.0f}" text-anchor="middle" '
                 f'font-family="sans-serif" font-size="12" '
                 f'transform="rotate(-90 18 {mt+ph/2:.0f})">{ylabel}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main() -> int:
    rows = list(csv.DictReader(open("res/all/hess_all.csv", encoding="utf-8")))
    T = [int(r["hess_restarts_used"]) for r in rows
         if r["hess_status"] == "SAT" and r["slime_status"] == "SAT"]
    counts = hist(T)
    print("T: n=", len(T), "mediana", st.median(T), "max", max(T))
    print("suma histograma:", sum(c for _, c in counts))
    for lab, c in counts:
        print(f"  {lab:>10s}: {c}")

    coords = " ".join(f"({i+1},{c})" for i, (_, c) in enumerate(counts))
    ticks = ",".join(str(i + 1) for i in range(len(counts)))
    labels = ",".join(l for l, _ in counts)
    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.42\linewidth,",
             r"  ybar, bar width=10pt,",
             r"  xlabel={reinicios necesarios $T$ para alcanzar el modelo},",
             r"  ylabel={número de instancias},",
             r"  xtick={" + ticks + "},",
             r"  xticklabels={" + labels + "},",
             r"  x tick label style={rotate=45, anchor=east, font=\tiny},",
             r"  xmin=0.3, xmax=" + f"{len(counts)+0.7}" + ",",
             r"  ymin=0, grid=major,",
             r"  tick label style={font=\small}, label style={font=\small}]",
             r"\addplot[fill=blue!55, draw=blue!70!black] coordinates {" + coords + "};",
             r"\end{axis}",
             r"\end{tikzpicture}"]
    (OUT / "fig_T.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    svg_bars(OUT / "fig_T.svg", counts,
             "Reinicios necesarios T hasta el modelo (296 instancias SAT)", "T",
             "instancias")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
