#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Figuras del estudio completo (res/all/hess_all.csv) y de la extension."""
from __future__ import annotations

import csv
import math
import statistics as st
from pathlib import Path

from plots import plot_svg

OUT = Path("figs")
OUT.mkdir(exist_ok=True)


def fit(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx, my = sum(lx) / n, sum(ly) / n
    num = sum((a - mx) * (b - my) for a, b in zip(lx, ly))
    den = sum((a - mx) ** 2 for a in lx)
    al = num / den
    c = math.exp(my - al * mx)
    ss_t = sum((b - my) ** 2 for b in ly)
    ss_r = sum((b - (math.log(c) + al * a)) ** 2 for a, b in zip(lx, ly))
    return al, c, 1 - ss_r / ss_t


def q(xs, p):
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def main() -> int:
    rows = list(csv.DictReader(open("res/all/hess_all.csv", encoding="utf-8")))
    ns = sorted({int(r["n"]) for r in rows})
    sl_med, sl_q1, sl_q3, h_med, h_q1, h_q3, steps, h_sec, sl_sec = \
        [], [], [], [], [], [], [], [], []
    for n in ns:
        sub = [r for r in rows if int(r["n"]) == n]
        sl = [float(r["slime_wall"]) for r in sub if r["slime_status"] == "SAT"]
        hs = [float(r["hess_wall"]) for r in sub if r["hess_status"] == "SAT"]
        stp = [int(r["hess_steps"]) for r in sub if r["hess_status"] == "SAT"]
        hi = [float(r["hess_sec"]) for r in sub if r["hess_status"] == "SAT"]
        si = [float(r["slime_sec"]) for r in sub if r["slime_status"] == "SAT"]
        sl_med.append(st.median(sl)); sl_q1.append(q(sl, .25)); sl_q3.append(q(sl, .75))
        h_med.append(st.median(hs)); h_q1.append(q(hs, .25)); h_q3.append(q(hs, .75))
        steps.append(st.median(stp)); h_sec.append(st.median(hi))
        sl_sec.append(st.median(si))

    plot_svg(OUT / "fig_tiempo.svg",
             [dict(name="SLIME (CDCL, 1 hilo)", xs=ns, ys=sl_med, color="#c0392b"),
              dict(name="HESS-C (R=2048, orden 1)", xs=ns, ys=h_med, color="#1f6fb2")],
             "n (variables)", "tiempo mediano de pared (s)",
             "624 instancias r=4.267: tiempo hasta el modelo verificado", logy=True)

    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.44\linewidth,",
             r"  xlabel={$n$ (variables)}, ylabel={tiempo mediano de pared (s)},",
             r"  ymode=log, ymin=5e-3, ymax=30,",
             r"  grid=both, legend pos=north west, legend cell align=left,",
             r"  tick label style={font=\small}, label style={font=\small}]"]
    for name, med, q1, q3, col, mk in (
            ("SLIME (CDCL, 1 hilo)", sl_med, sl_q1, sl_q3, "red!70!black", "*"),
            ("HESS-C ($R=2048$, orden 1)", h_med, h_q1, h_q3, "blue!70!black", "square*")):
        coords = " ".join(
            f"({n},{m:.6g}) += (0,{max(u-m,1e-9):.6g}) -= (0,{max(m-l,1e-9):.6g})"
            for n, m, l, u in zip(ns, med, q1, q3))
        lines.append(
            rf"\addplot+[mark={mk}, thick, color={{{col}}}, error bars/.cd, "
            rf"y dir=both, y explicit] coordinates {{{coords}}};")
        lines.append(rf"\addlegendentry{{{name}}}")
    lines.append(r"\draw[dashed, gray] (axis cs:300,5e-3) -- (axis cs:300,30);")
    lines.append(r"\node[gray, font=\footnotesize, rotate=90, anchor=south] "
                 r"at (axis cs:296,0.6) {censura de la certificación};")
    lines += [r"\end{axis}", r"\end{tikzpicture}"]
    (OUT / "fig_tiempo.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    idx = [i for i, n in enumerate(ns) if n <= 290]
    a, c, r2 = fit([ns[i] for i in idx], [steps[i] for i in idx])
    b, c2, r2b = fit([ns[i] for i in idx], [h_sec[i] for i in idx])
    d, c3, r2c = fit([ns[i] for i in idx], [sl_sec[i] for i in idx])
    print(f"pasos  ~ {c:.3g} n^{a:.2f}  R2={r2:.3f}")
    print(f"t_HESS ~ {c2:.3g} n^{b:.2f}  R2={r2b:.3f}")
    print(f"t_SLIME~ {c3:.3g} n^{d:.2f}  R2={r2c:.3f}")

    xs_fit = [ns[i] for i in idx]
    ys_fit = [c * (x ** a) for x in xs_fit]
    plot_svg(OUT / "fig_pasos.svg",
             [dict(name="pasos medianos (HESS-C)", xs=ns, ys=steps, color="#1f6fb2"),
              dict(name=f"ajuste $C n^{{{a:.2f}}}$", xs=xs_fit, ys=ys_fit,
                   color="#e67e22", dash=True)],
             "n (variables)", "pasos (volteos evaluados), mediana",
             "Crecimiento empirico de HESS-C", logy=True)
    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.44\linewidth,",
             r"  xlabel={$n$ (variables)}, ylabel={pasos (volteos evaluados)},",
             r"  ymode=log, xmode=log, grid=both, legend pos=north west,",
             r"  legend cell align=left, tick label style={font=\small},",
             r"  label style={font=\small}]"]
    coords = " ".join(f"({n},{y:.6g})" for n, y in zip(ns, steps))
    lines.append(rf"\addplot+[mark=*, thick, color={{blue!70!black}}] "
                 rf"coordinates {{{coords}}};")
    lines.append(r"\addlegendentry{pasos medianos (HESS-C)}")
    coords = " ".join(f"({x},{y:.6g})" for x, y in zip(xs_fit, ys_fit))
    lines.append(rf"\addplot+[mark=none, dashed, thick, color={{orange!80!black}}] "
                 rf"coordinates {{{coords}}};")
    lines.append(rf"\addlegendentry{{ajuste $C n^{{{a:.2f}}}$}}")
    lines += [r"\end{axis}", r"\end{tikzpicture}"]
    (OUT / "fig_pasos.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # extension
    ext = list(csv.DictReader(open("res/ext/ext.csv", encoding="utf-8")))
    ens = sorted({int(r["n"]) for r in ext})
    frac = []
    for n in ens:
        sub = [r for r in ext if int(r["n"]) == n]
        ok = [r for r in sub if r["hess_status"] == "SAT"]
        frac.append(len(ok) / len(sub))
        print(f"ext n={n}: {len(ok)}/{len(sub)} = {frac[-1]:.2f}")
    plot_svg(OUT / "fig_extension.svg",
             [dict(name="fraccion resuelta (HESS-C)", xs=ens, ys=frac, color="#1f6fb2")],
             "n (variables)", "fraccion con modelo verificado",
             "Extension: 48 instancias por tamano, R=2048", logy=False)
    lines = [r"\begin{tikzpicture}",
             r"\begin{axis}[width=0.92\linewidth,height=0.40\linewidth,",
             r"  xlabel={$n$ (variables)}, ylabel={fraccion resuelta},",
             r"  grid=both, legend pos=south west, tick label style={font=\small},",
             r"  label style={font=\small}, ymin=0, ymax=1]"]
    coords = " ".join(f"({n},{f:.4f})" for n, f in zip(ens, frac))
    lines.append(rf"\addplot+[mark=*, thick, color={{blue!70!black}}] "
                 rf"coordinates {{{coords}}};")
    lines.append(r"\addlegendentry{fraccion con modelo verificado ($R=2048$)}")
    lines += [r"\end{axis}", r"\end{tikzpicture}"]
    (OUT / "fig_extension.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
