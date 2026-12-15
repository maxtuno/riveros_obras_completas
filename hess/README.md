# HESS — banco de pruebas, datos e instrucciones

Material reproducible del estudio experimental del artículo **HESS**
(`../HESS.tex` / `../HESS.pdf`, original en español; `../HESS_EN.tex` /
`../HESS_EN.pdf`, espejo en inglés): certificación con SLIME, evaluación
completa, barrido de parámetros, presupuesto de reinicios, detector estadístico
de UNSAT y extensión. Resultados y tablas: **`RESULTADOS.md`**.

Las dos implementaciones de referencia están **en la carpeta principal**, no
aquí:

| fichero (carpeta principal) | contenido |
|---|---|
| `../hess_sat.c` | implementación de referencia en C11, un solo archivo, sin dependencias, con la cabecera de derechos reservados |
| `../hess_sat.py` | espejo en Python equivalente bit a bit a la C (mismo generador, mismas estructuras, mismo orden de operaciones) |
| `../hess_sat_c.exe` | binario compilado (se regenera con el comando de abajo) |

Esta carpeta `hess/` contiene lo demás: los scripts del estudio, las
comprobaciones, las figuras, los datos, las instancias `.cnf` y el generador.

## Puesta en marcha

Desde la carpeta principal del repositorio:

```bash
gcc -O2 -std=c11 -Wall -Wextra -o hess_sat_c.exe hess_sat.c
hess_sat_c.exe --selftest
python hess_sat.py --selftest
cd hess
python equiv_test.py          # C vs Python: 7/7 idénticas bit a bit
python check_weights.py       # umbral con pesos (40 instancias)
```

Los scripts resuelven la ruta del binario con `paths.py` (`hess_exe()`), de modo
que funcionan tanto desde `hess/` como desde la carpeta principal, y también con
la variable de entorno `HESS_EXE`:

```bash
HESS_EXE=../hess_sat_c.exe python equiv_test.py
```

## Ficheros

### Comprobaciones

| fichero | contenido |
|---|---|
| `paths.py` | rutas compartidas (`hess_exe()`, `hess_py()`, `require_exe()`) |
| `equiv_test.py` | equivalencia bit a bit `hess_sat.c` ↔ `hess_sat.py` sobre `res/equiv/` |
| `check_weights.py` | umbral con pesos: \(B=W-4\Gamma\), \(U=B+4\sum_C\gamma_C\) (enumeración exhaustiva, 40 instancias) |
| `regress_check.py` | regresión: los resultados deben reproducir `res/main/hess.csv` |
| `test_infbreak.py`, `test_infbreak_c.py` | `inf-break` con re-muestreo y sin presupuesto no termina (Python y C) |
| `verify_paper.py` | relee `../HESS.tex` (o la ruta que se le pase) y recalcula sus cifras desde los CSV |
| `random78.py` | Monte Carlo de \(E[\mathrm{sat}(\textsc{Random})]=7m/8\) |

### Estudio

| fichero | contenido |
|---|---|
| `gen_instances.py` | generador 3-SAT uniforme **sin modelo plantado** (semillas `600000+1000n+i`) |
| `slime_tools.py` | invocación de SLIME (CDCL monohilo, `--no-hess --no-model --parallel off`) |
| `bench.py` | certificación SLIME + ejecución HESS + verificación independiente del modelo |
| `eval_all.py` | HESS sobre **todas** las instancias (SAT, UNSAT y timeouts de SLIME) |
| `confusion.py` | matriz de confusión HESS × SLIME y control negativo |
| `sweep.py` | barridos de reinicios (`--family restarts`) y de opciones (`--family options`) |
| `detector_report.py` | detector de UNSAT: cobertura, tasas de error, cola \((1-p)^R\) |
| `opt_report.py` | tabla del barrido de parámetros |
| `final_tables.py` | tablas por \(n\) y ajustes de ley de potencia |
| `bigR.py` | presupuestos \(R=8192\) y \(R=32768\) sobre las UNKNOWN con \(n\ge290\) |
| `extend.py`, `ext_summary.py` | extensión a \(n=350\ldots600\) |
| `detector.py`, `unsat_check.py`, `analyze.py` | utilidades de análisis del detector y de las instancias |

### Figuras

| fichero | contenido |
|---|---|
| `plots.py` | generador SVG mínimo y series comunes |
| `figs_all.py` | `figs/fig_tiempo.tex/.svg` y `figs/fig_pasos.tex/.svg` (HESS vs SLIME, pasos) |
| `figs_restarts.py` | `figs/fig_restarts.tex/.svg` (cobertura y falsos UNSAT vs \(R\)) |
| `figs_hist.py` | `figs/fig_T.tex/.svg` (histograma de reinicios necesarios \(T\)) |
| `figs_en.py` | versiones inglesas `figs/fig_*_en.tex` (sustituye solo las etiquetas visibles) |
| `figs_readme.py` | versiones inglesas en SVG para el README principal `figs/fig_*_en.svg` |
| `build_en.py` | ensambla `../HESS_EN.tex` desde `_en_p1..5.tex` y comprueba la estructura |
| `check_mirror.py` | comprueba que el espejo inglés reproduce estructura y cifras |

### Datos

| ruta | contenido |
|---|---|
| `res/main/instances/*.cnf` | las **624 instancias** del banco (13 tamaños × 48) |
| `res/main/certify.csv` | certificación de SLIME (296 SAT, 256 UNSAT, 72 timeouts) |
| `res/main/hess.csv`, `summary.csv` | ejecución de HESS y resumen por tamaño |
| `res/all/hess_all.csv` | una fila por instancia: estado, satisfechas, déficit, pasos, reinicios, tiempos, verificación |
| `res/all/bigR.csv` | presupuestos crecientes \(R=8192, 32768\) |
| `res/sweep/sweep_restarts.csv`, `sweep_options.csv` | barridos |
| `res/ext/ext.csv`, `res/ext/instances/` | extensión a \(n=350,400,500,600\) |
| `res/equiv/*.cnf` | siete instancias para la equivalencia bit a bit |
| `out/*.txt` | salidas guardadas de las ejecuciones (confusión, detector, barridos, tablas) |

Los `.cnf` del banco se regeneran con `gen_instances.py`; las semillas son
`600000+1000n+i` con \(i=0,\dots,47\).

La iteración anterior del solver (la variante optimizada auditada y el material
de trabajo de aquella revisión: instancias de sondeo, generador antiguo y
bitácoras) **se retiró** de esta carpeta: ni los scripts del banco ni los
resultados la necesitan. El registro de aquella revisión es la entrada 14 de
`../PEER_REVIEW.md`; el material sigue accesible en el historial de git del
repositorio.

Los cuatro scripts que operan sobre las fuentes `.tex` del artículo
(`verify_paper.py`, `build_en.py`, `check_mirror.py`, `figs_en.py`) se incluyen
como referencia del criterio de auditoría: releen el `.tex`, extraen sus cifras
y las recalculan desde los CSV. Necesitan esas fuentes, que no se distribuyen en
el repositorio público (los documentos se publican solo en PDF); el resto del
banco se ejecuta sin ellas. Las figuras `figs/*.tex` (fragmentos pgfplots que el
artículo inserta con `\input`) tampoco se distribuyen: se regeneran con
`figs_all.py`, `figs_restarts.py` y `figs_hist.py`, y sus versiones SVG sí están
en `figs/`.

## Reproducción completa

```bash
# carpeta principal
gcc -O2 -std=c11 -Wall -Wextra -o hess_sat_c.exe hess_sat.c
hess_sat_c.exe --selftest
python hess_sat.py --selftest

cd hess
python check_weights.py
python equiv_test.py
python test_infbreak.py ; python test_infbreak_c.py

python bench.py --sizes 40,60,80,100,120,150,180,200,230,260,290,320,350 \
       --gen 48 --cert-timeout 60 --workers 12 --phase certify --outdir res/main
python eval_all.py --restarts 2048 --workers 12
python confusion.py
python sweep.py --family restarts
python sweep.py --family options --sizes 100,150,200,230 --per-n 12
python detector_report.py
python opt_report.py
python final_tables.py
python bigR.py --restarts 8192 ; python bigR.py --restarts 32768
python extend.py --sizes 350,400,500,600 --gen 48 --restarts 2048
python figs_all.py ; python figs_restarts.py ; python figs_hist.py
python figs_readme.py
# las cuatro lineas siguientes necesitan las fuentes .tex del articulo
python figs_en.py
python build_en.py ; python check_mirror.py
python verify_paper.py ; python verify_paper.py ../HESS_EN.tex
```

Entorno del estudio: Windows, CPU AMD64 (24 procesadores lógicos), `gcc` 16.2.0
con `-O2`, Python 3.14 y SLIME del entorno del sistema; 12 procesos
concurrentes en el arnés. SLIME se invoca siempre como

```
slime.exe --no-hess --no-model --parallel off --cdcl --stats instancia.cnf
```

con un tope de 60 s, y ese mismo tiempo es la medida de SLIME.

## Resumen en una línea

Sobre 624 instancias de 3-SAT aleatorio duro (\(m/n=4.267\), sin modelo
plantado), con \(R=2048\) reinicios, HESS resuelve las 296 SAT certificadas por
SLIME y 22 más que SLIME no resuelve en 60 s (todos los modelos verificados por
un programa independiente), deja en UNKNOWN las 256 UNSAT certificadas y nunca
emite un modelo inválido: 0 discrepancias sobre las 552 instancias que SLIME
certifica. La reparación WalkSAT es imprescindible; el orden 2 no compensa
frente a más reinicios; el detector de UNSAT basado en agotar reinicios tiene
1 falso UNSAT conocido entre las 75 candidatas difíciles.

## Convención de estatuto

`[DEMOSTRADO]` prueba completa; `[MODELO]` válido bajo hipótesis declarada;
`[CONJETURA]` sin prueba; `[VERIFICADO-COMPUTACIONAL]` comprobado por código
reproducible (no demuestra); `[METAFORMAL]` afirmación sobre el marco. Los
números de este banco son **evidencia computacional**: no demuestran teoremas.
