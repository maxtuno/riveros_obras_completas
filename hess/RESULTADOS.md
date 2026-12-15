# Registro experimental — HESS-SAT (C y Python) frente a SLIME

Material reproducible de la campaña descrita en `HESS.tex` (Sección
«Estudio experimental»). Todos los números de este documento salen de los CSV
de `hess/res/` y se regeneran con los comandos de la última sección.

## 0. Artefactos

| fichero | papel |
|---|---|
| `../hess_sat.c` | implementación de referencia C11, un solo archivo, sin dependencias |
| `../hess_sat.py` | espejo en Python equivalente bit a bit a la C |
| `legacy/hess_sat.py` | versión optimizada auditada (iteración anterior) |
| `audit_hess.py` | auditoría A1–A8 de `legacy/hess_sat.py` |
| `check_weights.py` | verifica \(B=W-4\Gamma\) y \(U=B+4\sum\gamma_C\) con pesos |
| `gen_instances.py` | generador 3-SAT uniforme **sin modelo plantado** |
| `bench.py` | certificación SLIME + ejecución HESS + verificación independiente |
| `eval_all.py` | ejecuta HESS sobre **todas** las instancias (SAT/UNSAT/timeouts) |
| `confusion.py` | matriz de confusión HESS × SLIME |
| `sweep.py` | barrido de reinicios y de opciones |
| `detector_report.py` | detector de UNSAT: cobertura, tasas de error, cola |
| `opt_report.py`, `final_tables.py`, `figs_all.py`, `figs_restarts.py`, `figs_hist.py` | tablas y figuras |
| `verify_paper.py` | relee `HESS.tex` (o `HESS_EN.tex`) y recalcula sus cifras desde los CSV |
| `figs_en.py`, `build_en.py`, `check_mirror.py` | espejo inglés: figuras, ensamblado de `../HESS_EN.tex` y comprobación estructural |
| `test_infbreak.py`, `test_infbreak_c.py` | `inf-break` sin presupuesto no termina (Python y C) |
| `bigR.py` | presupuestos \(R=8192\) y \(R=32768\) sobre los UNKNOWN a \(n\ge290\) |
| `extend.py`, `ext_summary.py` | extensión a \(n=350\ldots600\) |

## 1. Correcciones aplicadas a la implementación

| # | defecto | efecto | estado |
|---|---|---|---|
| 1 | umbral adaptativo usaba \(B=W-4m\) en vez de \(B=W-4\Gamma\), \(\Gamma=\sum_C\gamma_C\) | modo adaptativo incorrecto en cuanto \(\gamma_C>1\) | corregido en C; `check_weights.py` verifica la fórmula |
| 2 | el presupuesto \(M\) se comprobaba **después** del `break` de variante | `inf-break` no terminaba ni con \(M\) finito | corregido (C y Python) |
| 3 | `inf-break` con re-muestreo: cada época dura 1 movimiento | heurística degenerada, 200× más lenta | demostrado (Lema 5.9) y documentado; fuera de la configuración recomendada |

`test_infbreak.py` y `test_infbreak_c.py` cierran el punto 3 por los dos lados:
sobre una instancia UNSAT certificada, con `--max-moves 0` y sin tope de reloj,
ninguna de las dos implementaciones termina en 10 s (cada época gasta un
movimiento y el número de épocas no está acotado). Con `--max-moves` finito
terminan ambas.
| 4 | `polish_cnf` con `list.pop(0)` | \(O(n)\) por extracción | cola circular \(O(1)\) |
| 5 | `config.start` («zeros», «best») ignorado | documentación engañosa | campo eliminado; el arranque es siempre uniforme |

`sweep_options` confirmó el defecto 3 antes de la corrección: 48/48 ejecuciones
`inf-break` con \(M=\text{ninguno}\) agotaron un tope de 900 s.

## 2. Evaluación completa, \(R=2048\), 624 instancias

| | SLIME SAT | SLIME UNSAT |
|---|---|---|
| **HESS SAT** | 296 | **0** |
| **HESS UNKNOWN** | **0** | 256 |

* 552 instancias certificadas por SLIME: correspondencia exacta.
* 72 instancias donde SLIME agota 60 s: HESS resuelve 22 con modelo verificado
  (certificados SAT **nuevos**) y deja 50 en UNKNOWN.
* 318 modelos emitidos, 318 verificados por un verificador Python
  independiente del código C; 0 inválidos; 0 falsos SAT.
* Tiempo mediano hasta el modelo: HESS 0.0126 s, SLIME 0.0270 s (razón mediana
  2.7×, máxima 2431×). Subconjunto con SLIME ≥ 1 s (53 instancias):
  6.689 s vs 0.0743 s (88×). Máximo de HESS: 2.74 s.

## 3. Parámetros (48 instancias, \(n\in\{100,150,200,230\}\), \(R=64\))

| configuración | SAT | t mediana (s) |
|---|---|---|
| orden 1, `inf`, repair | 23/24 | 0.062 |
| orden 1, `classic`, repair | 23/24 | 0.054 |
| orden 1, `inf`, repair, adaptativo | 23/24 | 0.053 |
| orden 1, `inf-break`, \(M=2\cdot10^4\) | 23/24 | 13.06 |
| orden 1,2, `inf`, repair | 24/24 | 0.475 |
| orden 1, `inf`, **sin** repair | 4/24 | 0.037 |
| orden 1, `inf`, repair, \(R=256\) | 24/24 | 0.171 |

* WalkSAT es imprescindible (4/24 sin él).
* El orden 2 no compensa: \(1.71\times10^6\) pasos con \(R=64\) y órdenes
  \(\{1,2\}\) frente a \(0.63\times10^6\) con orden 1 y \(R=256\), misma
  cobertura.
* Óptimo recomendado: orden 1, `inf`, repair, \(R\) tanto como permita el
  presupuesto.

## 4. Presupuesto de reinicios y detector de UNSAT

Regla \(D_R\): si HESS con \(R\) reinicios devuelve UNKNOWN, clasificar como
*candidata a UNSAT*. Bajo satisfacibilidad, la probabilidad de error es
\((1-p)^R\), con \(p\) la probabilidad de éxito por reinicio.

| \(R\) | \(P(\text{modelo}\mid\text{SAT})\) | falsos UNSAT | t mediana (s) |
|---|---|---|---|
| 8 | 0.6993 | 0.2580 | 0.022 |
| 32 | 0.8682 | 0.1322 | 0.039 |
| 128 | 0.9831 | 0.0192 | 0.092 |
| 512 | 0.9966 | 0.0039 | 0.225 |
| 2048 | 1.0000 | 0.0000 | 0.428 |

* Reinicios necesarios \(T\) sobre las 296 SAT certificadas: mediana 3,
  p90 = 40, p99 = 161, máximo 1463.
* Sobre las 552 certificadas, \(D_{2048}\) tiene precisión 1.000 en ambas
  clases.
* Sobre las 75 instancias UNKNOWN con \(n\ge290\), \(R=8192\) no resuelve
  ninguna y \(R=32768\) resuelve **una** (`r4267_n0350_s950022`, 12101
  reinicios, 46.7 s): 1 falso UNSAT entre 75 candidatas (1.3 %).
* **No funciona**: ni el déficit final ni \(\rho=\mathrm{best\_hits}/R\)
  separan UNSAT de SAT-no-resuelta (\(\rho\) mediana 0.999 en UNSAT y 0.969 en
  SAT no resueltas a \(R=32\)). El único discriminador útil es agotar
  reinicios.
* Estatuto: clasificador **estadístico**, no prueba. El binario emite
  `unsat_candidate=1` junto a `UNKNOWN` y nunca presenta eso como UNSAT.

## 5. Equivalencia Python ↔ C

`hess_sat.py` (raíz) replica `hess_sat.c`: mismo parser, mismas estructuras
(ocurrencias CSR, lista de insatisfechas con borrado por intercambio, cola
circular), mismo generador (splitmix64 + xorshift64\*) y mismo orden de
operaciones. Sin presupuesto de reloj coinciden campo a campo:

```
n=12  C: status=SAT steps=61 ru=1 br=1 bh=1     PY: idem, mismo modelo
n=30  C: status=UNKNOWN steps=5766 ru=8 br=2 bh=7   PY: idem
```

Ambos `--selftest` pasan (10/10 en C, 10/10 en Python).

## 6. Reproducción

```
gcc -O2 -std=c11 -Wall -Wextra -o hess_sat_c.exe hess_sat.c
hess_sat_c.exe --selftest
python ../hess_sat.py --selftest
python audit_hess.py                    # auditoría de legacy/hess_sat.py (9/9)
python check_weights.py                 # umbral con pesos (40 instancias)
python bench.py --sizes 40,60,80,100,120,150,180,200,230,260,290,320,350 \
       --gen 48 --cert-timeout 60 --workers 12 --phase certify --outdir res/main
python eval_all.py --restarts 2048 --workers 12
python confusion.py
python sweep.py --family restarts
python sweep.py --family options --sizes 100,150,200,230 --per-n 12
python detector_report.py ; python opt_report.py ; python final_tables.py
python bigR.py --restarts 8192 ; python bigR.py --restarts 32768
python extend.py --sizes 350,400,500,600 --gen 48 --restarts 2048
python figs_all.py ; python figs_restarts.py ; python figs_hist.py
python test_infbreak.py ; python test_infbreak_c.py
python verify_paper.py                 # todas las cifras del .tex contra los CSV
python figs_en.py                      # figuras en ingles (espejo)
python build_en.py                     # ensambla ../HESS_EN.tex + estructura
python check_mirror.py                 # cifras y figuras del espejo
python verify_paper.py ../HESS_EN.tex  # auditoria numerica del espejo
```

## 7. Espejo en inglés

`../HESS_EN.tex` es la edición inglesa de `../HESS.tex`: mismas secciones,
mismos entornos (5 teoremas, 5 lemas, 5 proposiciones, 3 corolarios, 1
definición, 6 observaciones, 16 demostraciones, 7 tablas, 5 figuras,
3 algoritmos, 50 etiquetas, 39 referencias cruzadas, 10 entradas de
bibliografía) y el mismo multiconjunto de cifras (1137 tokens numéricos).

Se edita en `_en_p1.tex` … `_en_p5.tex` y `build_en.py` lo ensambla y comprueba
la estructura; `check_mirror.py` comprueba cifras y figuras; `figs_en.py`
produce `figs/fig_*_en.tex` a partir de las figuras españolas sustituyendo solo
las etiquetas visibles. `verify_paper.py` acepta la ruta del documento, de modo
que la misma auditoría numérica corre sobre los dos idiomas.

Compilación: `pdflatex HESS_EN.tex` (tres pasadas). 32 páginas, 0 errores,
0 overfull.

Datos: `hess/res/main/certify.csv`, `hess/res/all/hess_all.csv`, `hess/res/all/bigR.csv`,
`hess/res/sweep/sweep_restarts.csv`, `hess/res/sweep/sweep_options.csv`,
`hess/res/ext/ext.csv`. Semillas: generación `600000+1000n+i`; HESS semilla 1;
SLIME `--no-hess --no-model --parallel off --cdcl --stats`, tope 60 s.
