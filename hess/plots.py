#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figuras y estadisticas globales del experimento HESS-C vs SLIME.

Lee res/main/summary.csv, res/main/hess.csv y res/ext/ext.csv y genera:
  fig_tiempo.tex / .svg     tiempo extremo a extremo mediano vs n (log y)
  fig_pasos.tex  / .svg     pasos medianos de HESS vs n (log-log) + ajuste
  fig_extension.tex / .svg  extension: fraccion resuelta y tiempo vs n
y las estadisticas globales por stdout.

Uso: python plots.py
"""
from __future__ import annotations

import csv
import math
import statistics as st
from pathlib import Path

OUT = Path("figs")
OUT.mkdir(exist_ok=True)


def load(p):
    return list(csv.DictReader(Path(p).open(encoding="utf-8")))


def fit_loglog(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx, my = sum(lx) / n, sum(ly) / n
    num = sum((a - mx) * (b - my) for a, b in zip(lx, ly))
    den = sum((a - mx) ** 2 for a in lx)
    alpha = num / den
    c = math.exp(my - alpha * mx)
    ss_tot = sum((b - my) ** 2 for b in ly)
    ss_res = sum((b - (math.log(c) + alpha * a)) ** 2 for a, b in zip(lx, ly))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return alpha, c, r2


# ----------------------------------------------------------------------
# SVG minimo (escala logaritmica en y, lineal en x)
# ----------------------------------------------------------------------
class Svg:
    def __init__(self, w=760, h=460, ml=80, mr=30, mt=30, mb=60):
        self.w, self.h = w, h
        self.ml, self.mr, self.mt, self.mb = ml, mr, mt, mb
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def save(self, path):
        body = "\n".join(self.parts)
        Path(path).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}">\n'
            f'<rect width="100%" height="100%" fill="white"/>\n'
            f'<g font-family="Helvetica,Arial,sans-serif" font-size="12">{body}</g>\n</svg>\n',
            encoding="utf-8")


def plot_svg(path, series, xlabel, ylabel, title, logy=True, xlog=False):
    """series: lista de dict(name, xs, ys, color, dash)."""
    s = Svg()
    allx = [x for se in series for x in se["xs"]]
    ally = [y for se in series for y in se["ys"] if y > 0]
    xmin, xmax = min(allx), max(allx)
    ymin, ymax = min(ally), max(ally)
    if logy:
        ymin, ymax = math.log10(ymin), math.log10(ymax)
        pad = 0.08 * (ymax - ymin) or 0.5
        ymin -= pad; ymax += pad
    else:
        pad = 0.08 * (ymax - ymin) or 1
        ymin = 0; ymax += pad
    xpad = 0.06 * (xmax - xmin)
    xmin -= xpad; xmax += xpad

    def px(x):
        return s.ml + (x - xmin) / (xmax - xmin) * (s.w - s.ml - s.mr)

    def py(y):
        v = math.log10(y) if logy else y
        return s.h - s.mb - (v - ymin) / (ymax - ymin) * (s.h - s.mt - s.mb)

    # ejes y rejilla
    yt = 10 ** math.floor(ymin) if logy else ymin
    ticks = []
    if logy:
        e = math.floor(ymin)
        while e <= ymax:
            ticks.append(10 ** e)
            e += 1
    else:
        step = (ymax - ymin) / 4
        ticks = [ymin + i * step for i in range(5)]
    for t in ticks:
        if t <= 0:
            continue
        yy = py(t)
        if s.mt <= yy <= s.h - s.mb + 1:
            s.add(f'<line x1="{s.ml}" y1="{yy:.1f}" x2="{s.w - s.mr}" y2="{yy:.1f}" '
                  f'stroke="#e8e8e8"/>')
            lab = f"{t:.0e}" if logy else f"{t:.3g}"
            s.add(f'<text x="{s.ml - 6}" y="{yy + 4:.1f}" text-anchor="end" '
                  f'fill="#333">{lab}</text>')
    for x in sorted(set(allx)):
        if x in (xmin, xmax):
            continue
        xx = px(x)
        s.add(f'<line x1="{xx:.1f}" y1="{s.mt}" x2="{xx:.1f}" y2="{s.h - s.mb}" '
              f'stroke="#f2f2f2"/>')
        s.add(f'<text x="{xx:.1f}" y="{s.h - s.mb + 18}" text-anchor="middle" '
              f'fill="#333">{x}</text>')
    for x in (xmin + 0.0, xmax):
        pass
    s.add(f'<line x1="{s.ml}" y1="{s.h - s.mb}" x2="{s.w - s.mr}" y2="{s.h - s.mb}" '
          f'stroke="#444"/>')
    s.add(f'<line x1="{s.ml}" y1="{s.mt}" x2="{s.ml}" y2="{s.h - s.mb}" stroke="#444"/>')
    s.add(f'<text x="{(s.ml + s.w - s.mr)/2:.0f}" y="{s.h - 18}" text-anchor="middle" '
          f'font-size="13">{xlabel}</text>')
    s.add(f'<text x="16" y="{(s.mt + s.h - s.mb)/2:.0f}" text-anchor="middle" font-size="13" '
          f'transform="rotate(-90 16 {(s.mt + s.h - s.mb)/2:.0f})">{ylabel}</text>')
    s.add(f'<text x="{(s.ml + s.w - s.mr)/2:.0f}" y="18" text-anchor="middle" '
          f'font-size="14" font-weight="bold">{title}</text>')

    for se in series:
        pts = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in zip(se["xs"], se["ys"]))
        dash = ' stroke-dasharray="6 4"' if se.get("dash") else ""
        s.add(f'<polyline points="{pts}" fill="none" stroke="{se["color"]}" '
              f'stroke-width="2"{dash}/>')
        for x, y in zip(se["xs"], se["ys"]):
            s.add(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="3.5" '
                  f'fill="{se["color"]}"/>')
    # leyenda
    ly = s.mt + 6
    for se in series:
        s.add(f'<line x1="{s.w - s.mr - 150}" y1="{ly + 6}" x2="{s.w - s.mr - 120}" '
              f'y2="{ly + 6}" stroke="{se["color"]}" stroke-width="2"'
              f'{" stroke-dasharray=\"6 4\"" if se.get("dash") else ""}/>')
        s.add(f'<text x="{s.w - s.mr - 114}" y="{ly + 10}" font-size="11">{se["name"]}</text>')
        ly += 18
    s.save(path)


# ----------------------------------------------------------------------
def main() -> int:
    summ = load("res/main/summary.csv")
    hess = load("res/main/hess.csv")
    ext = load("res/ext/ext.csv")

    ns = [int(r["n"]) for r in summ]
    slime_med = [float(r["slime_med"]) for r in summ]
    hess_med = [float(r["hess_med"]) for r in summ]
    steps_med = [float(r["steps_med"]) for r in summ]
    slime_int = [float(r["slime_int_med"]) for r in summ]
    hess_int = [float(r["hess_int_med"]) for r in summ]

    # ---- estadisticas globales -------------------------------------
    solved = [r for r in hess if r["hess_status"] == "SAT"]
    satcert = len(hess)
    sp = [float(r["slime_wall"]) / float(r["hess_wall"]) for r in solved]
    print(f"instancias SAT certificadas por SLIME: {satcert}")
    print(f"resueltas por HESS (R=2048): {len(solved)} ({100*len(solved)/satcert:.1f}%)")
    print(f"modelos invalidos: {sum(1 for r in solved if r['hess_model_ok'] != '1')}")
    print(f"mediana SLIME (pared): {st.median([float(r['slime_wall']) for r in solved]):.4f} s")
    print(f"mediana HESS  (pared): {st.median([float(r['hess_wall']) for r in solved]):.4f} s")
    print(f"ratio SLIME/HESS por instancia: mediana {st.median(sp):.2f}x, "
          f"min {min(sp):.2f}x, max {max(sp):.2f}x, "
          f"HESS mas rapido en {sum(1 for x in sp if x > 1)}/{len(sp)}")
    hard = [r for r in solved if float(r["slime_wall"]) >= 1.0]
    if hard:
        print(f"subconjunto duro (SLIME >= 1 s): {len(hard)} instancias; "
              f"mediana SLIME {st.median([float(r['slime_wall']) for r in hard]):.3f} s, "
              f"mediana HESS {st.median([float(r['hess_wall']) for r in hard]):.4f} s, "
              f"ratio {st.median([float(r['slime_wall'])/float(r['hess_wall']) for r in hard]):.1f}x")

    # ---- ajuste de ley de potencia (puntos sin censura: n <= 290) ----
    idx = [i for i, n in enumerate(ns) if n <= 290]
    a_s, c_s, r2_s = fit_loglog([ns[i] for i in idx], [steps_med[i] for i in idx])
    a_t, c_t, r2_t = fit_loglog([ns[i] for i in idx], [hess_int[i] for i in idx])
    a_l, c_l, r2_l = fit_loglog([ns[i] for i in idx], [slime_int[i] for i in idx])
    print(f"ajuste pasos HESS ~ C n^a  (40<=n<=290): a={a_s:.2f}, C={c_s:.3g}, R2={r2_s:.4f}")
    print(f"ajuste tiempo HESS ~ C n^b (40<=n<=290): b={a_t:.2f}, C={c_t:.3g}, R2={r2_t:.4f}")
    print(f"ajuste tiempo SLIME ~ C n^c(40<=n<=290): c={a_l:.2f}, C={c_l:.3g}, R2={r2_l:.4f}")

    # ---- fig 1: tiempo extremo a extremo ---------------------------
    plot_svg(OUT / "fig_tiempo.svg",
             [dict(name="SLIME (CDCL, 1 hilo)", xs=ns, ys=slime_med, color="#c0392b"),
              dict(name="HESS-C (R=2048, orden 1)", xs=ns, ys=hess_med, color="#1f6fb2")],
             "n (variables)", "tiempo mediano de pared (s)",
             "3-SAT aleatorio duro r=4.267: tiempo hasta el modelo verificado",
             logy=True)

    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.44\linewidth,",
             r"  xlabel={$n$ (variables)}, ylabel={tiempo mediano de pared (s)},",
             r"  ymode=log, ymin=5e-3, ymax=30,",
             r"  grid=both, legend pos=north west, legend cell align=left,",
             r"  tick label style={font=\small}, label style={font=\small}]"]
    for name, med, q1, q3, col, mk in (
            ("SLIME (CDCL, 1 hilo)", slime_med,
             [float(r["slime_q1"]) for r in summ], [float(r["slime_q3"]) for r in summ],
             "red!70!black", "*"),
            ("HESS-C ($R=2048$, orden 1)", hess_med,
             [float(r["hess_q1"]) for r in summ], [float(r["hess_q3"]) for r in summ],
             "blue!70!black", "square*")):
        coords = " ".join(
            f"({n},{m:.6g}) += (0,{max(u-m,1e-9):.6g}) -= (0,{max(m-l,1e-9):.6g})"
            for n, m, l, u in zip(ns, med, q1, q3))
        lines.append(
            rf"\addplot+[mark={mk}, thick, color={{{col}}}, error bars/.cd, "
            rf"y dir=both, y explicit] coordinates {{{coords}}};")
        lines.append(rf"\addlegendentry{{{name}}}")
    lines.append(r"\draw[dashed, gray] (axis cs:300,5e-3) -- (axis cs:300,30);")
    lines.append(r"\node[gray, font=\footnotesize, rotate=90, anchor=south] at (axis cs:296,0.6) {censura de la certificación};")
    lines += [r"\end{axis}", r"\end{tikzpicture}"]
    (OUT / "fig_tiempo.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- fig 2: pasos HESS log-log con ajuste ----------------------
    xs_fit = [ns[i] for i in idx]
    ys_fit = [c_s * (x ** a_s) for x in xs_fit]
    plot_svg(OUT / "fig_pasos.svg",
             [dict(name="pasos medianos (HESS-C)", xs=ns, ys=steps_med, color="#1f6fb2"),
              dict(name=f"ajuste $C n^{{{a_s:.2f}}}$", xs=xs_fit, ys=ys_fit,
                   color="#e67e22", dash=True)],
             "n (variables)", "pasos (volteos evaluados), mediana",
             "Crecimiento empirico de HESS-C en instancias duras", logy=True)

    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.44\linewidth,",
             r"  xlabel={$n$ (variables)}, ylabel={pasos (volteos evaluados)},",
             r"  ymode=log, xmode=log, grid=both, legend pos=north west,",
             r"  legend cell align=left, tick label style={font=\small},",
             r"  label style={font=\small}]"]
    coords = " ".join(f"({n},{y:.6g})" for n, y in zip(ns, steps_med))
    lines.append(rf"\addplot+[mark=*, thick, color={{blue!70!black}}] coordinates {{{coords}}};")
    lines.append(r"\addlegendentry{pasos medianos (HESS-C)}")
    coords = " ".join(f"({x},{y:.6g})" for x, y in zip(xs_fit, ys_fit))
    lines.append(rf"\addplot+[mark=none, dashed, thick, color={{orange!80!black}}] coordinates {{{coords}}};")
    lines.append(rf"\addlegendentry{{ajuste $C n^{{{a_s:.2f}}}$}}")
    lines += [r"\end{axis}", r"\end{tikzpicture}"]
    (OUT / "fig_pasos.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # ---- fig 3: extension -----------------------------------------
    ens = sorted({int(r["n"]) for r in ext})
    frac, tmed = [], []
    for n in ens:
        sub = [r for r in ext if int(r["n"]) == n]
        ok = [r for r in sub if r["hess_status"] == "SAT"]
        frac.append(len(ok) / len(sub))
        tmed.append(st.median([float(r["hess_wall"]) for r in ok]) if ok else 1.0)
    print("\nextension:")
    for n, f, t in zip(ens, frac, tmed):
        sub = [r for r in ext if int(r["n"]) == n]
        print(f"  n={n}: {sum(1 for r in sub if r['hess_status']=='SAT')}/{len(sub)} "
              f"= {f:.2f}, mediana {t:.3f} s")

    plot_svg(OUT / "fig_extension.svg",
             [dict(name="fraccion resuelta (HESS-C)", xs=ens, ys=frac, color="#1f6fb2")],
             "n (variables)", "fraccion de instancias con modelo verificado",
             "Extension: HESS-C con R=2048 sobre 48 instancias por tamano",
             logy=False)
    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.40\linewidth,",
             r"  xlabel={$n$ (variables)}, ylabel={fraccion resuelta},",
             r"  grid=both, legend pos=south west, tick label style={font=\small},",
             r"  label style={font=\small}, ymin=0, ymax=1]"]
    coords = " ".join(f"({n},{f:.4f})" for n, f in zip(ens, frac))
    lines.append(rf"\addplot+[mark=*, thick, color={{blue!70!black}}] coordinates {{{coords}}};")
    lines.append(r"\addlegendentry{fraccion con modelo verificado ($R=2048$)}")
    lines += [r"\end{axis}", r"\end{tikzpicture}"]
    (OUT / "fig_extension.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
