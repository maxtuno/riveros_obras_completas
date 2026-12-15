# Revisión de HESS.tex e implementaciones/benchmarks del workspace

Autor de la revisión: Xeno Math (investigador privado de matemática formal no estándar).
Material revisado: `HESS.tex`, `hess_sat.py`, `hess_sat_original.py`,
`generador_cnf.py`, `verify_fourier.py`, `test_equivalence.py`,
`test_equivalence_cnf.py`, `test_78.py`, `analisis_diff.py`, `sign_test.py`,
`benchmark_compare.py`, `benchmark_big.py`, `bench_speed.py`,
`consistency_test.py`, `experiment_sat.py`, `profile_hot.py`,
`verify_model.py`, y salidas almacenadas (`*_out*.txt`).

Convención de estatutos:
- [DEMOSTRADO]: prueba completa y verificable.
- [MODELO]: verdadero bajo un modelo/hipótesis declarada.
- [CONJETURA]: evidencia sin prueba.
- [VERIFICADO-COMPUTACIONAL]: comprobado por código reproducible (no demuestra).
- [METAFORMAL]: afirmación sobre el marco, no del objeto.

## Verificaciones ejecutadas en esta revisión

```
python hess_sat.py --selftest   -> 3/3 OK
python verify_fourier.py        -> todas OK (identidad score=4*sat y B=W-4m,
                                   barrido exhaustivo hasta n=14)
```

---

## 1. Inconsistencias del artículo con el código [VERIFICADO-COMPUTACIONAL]

Estas son correcciones factuales de bajo riesgo; todas se comprueban leyendo
`hess_sat.py`.

### 1.1 El Algoritmo 1 (Algoritmo ~\ref{alg:hessrun}) no describe la implementación

En `hess_maxlin` (líneas ~408–470 de `hess_sat.py`), el reinicio interno
(`restart`) **no** reanuda el mismo estado: cuando se pasa `rng`, crea un
estado nuevo desde una asignación aleatoria uniforme y reinicia
`top = glb = ∞`:

```python
if restart:
    if rng is not None:
        fresh = random_start(instance.n_original, rng)
        state = MaxLinState(instance, fresh)
        glb = math.inf
        top = math.inf
    continue
```

El artículo dice que `top` "no se reinicia entre barridos" (Sección 4.4) y el
pseudo-código del Algoritmo 1 tampoco lo reinicia. La implementación sí lo
reinicia, y además descarta el estado alcanzado. Esto cambia la semántica de
la variante `inf-break` respecto de la especificada.

**Acción**: o (a) actualizar el artículo para especificar el reinicio con
re-muestreo (recomendado: es lo que se midió experimentalmente), o (b)
cambiar la implementación para reanudar el estado (preserva la prueba de
terminación del Teorema ~\ref{thm:termination} sin cambios, porque `top`
sigue decreciendo). Si se elige (a), la prueba de terminación debe ajustarse:
el argumento actual "un barrido que continúa contiene al menos una mejora
estricta de `top`" falla, porque tras un reinicio con re-muestreo el barrido
puede continuar sin mejora de `top` global. Con re-muestreo, la terminación
se garantiza solo vía el presupuesto `M` o un contador de reinicios
finítos; hoy la implementación termina porque el portfolio tiene reinicios
finitos y `hess_maxlin` se invoca con `max_moves` implícito por barrido, pero
**no hay cota formal de terminación de `hess_maxlin` con `rng` y sin
`max_moves`** — es un bucle potencialmente no terminante en el peor caso
(cada reinicio puede no mejorar nunca). Esto es un hueco real del contrato.

### 1.2 La variante "geométrica" no existe en el código del workspace

El artículo (Sección ~\ref{sec:portfolio}, "Variante geométrica") y la tabla
de la Sección ~\ref{sec:experiments} describen una segunda fase con orden
espectral de Fiedler y pesos por ancho medio. En `hess_sat.py` no hay
ninguna referencia a Fiedler, laplaciano, geometría ni pesos reales: el
portfolio (`portfolio_configs`) tiene cuatro configuraciones
(`single`, `restarts`, `orders`, `adaptive`), todas con pesos enteros
unitarios o incrementos enteros (`max_clause_weight=8`). El artículo dice
que la variante vive en `hess_ksat.c` y `tools/hess_cuda`, que "no se
incluyen aquí"; sin embargo la tabla experimental reporta "Geométrico solo"
y "HESS nuevo (B + portfolio)" con 686/686, y el protocolo de
reproducibilidad invoca `bin/hess_ksat.exe`, ausente del workspace.

**Acción**: degradar la afirmación. Las filas de la Tabla ~\ref{tab:performance}
que dependen de binarios no presentes no son reproducibles desde este
workspace. Etiquetar como [MODELO] o retirarlas; dejar solo lo reproducible
aquí (selftest, `verify_fourier.py`, `test_equivalence*.py`, y los
benchmarks con `slime` si se tiene el oracle).

### 1.3 El docstring del módulo contradice al artículo sobre la garantía 3/4

`hess_sat.py` (versión nueva) afirma: "la garantia formal de 3/4 de MAX-3SAT
se obtiene del peinado final sobre la CNF". El artículo no enuncia ninguna
garantía 3/4, y `analisis_diff.py` (check C) mide exactamente esto: locales
de `polish_cnf` con razón < 3/4. La garantía 3/4 clásica es de
aleatorización+peinado (o de GSAT-WalkSAT con reinicios), no de un pulido
determinista por cola. La afirmación del docstring es falsa como está
formulada salvo que "peinado" incluya reinicios aleatorios con esperanza —
y entonces es esperanza, no garantía puntual.

**Acción**: corregir el docstring a "esperanza 7/8 por asignación inicial
aleatoria y mejora monótona del pulido; sin garantía de aproximación
puntual", o añadir el teorema correspondiente con su prueba (que requeriría
randomización, fuera del contrato determinista actual).

### 1.4 `verify_fourier.py` verifica (A), (B), (C) — bien — pero solo hasta n=14

[VERIFICADO-COMPUTACIONAL] Barrido exhaustivo 2^14 = 16384 asignaciones.
Suficiente como smoke test, no como evidencia de escala. Propongo añadir un
test aleatorio de gran escala (p. ej. 10^5 asignaciones sobre instancias
n=60–100) con semilla fija; coste despreciable, cobertura mucho mejor.

### 1.5 La cota de trabajo del artículo ignora el materializado de movimientos

`ordered_moves` materializa `itertools.product(range(n), repeat=order)`:
para n=250 y order=2 son 62500 tuplas; para order=3, 15.6 millones de
tuplas (el guard `n**order > 2_000_000` lo salta, y `max_order_vars=30`
salta order≥3 para n>30). El artículo ya lo menciona en "Espacio", pero la
cota de tiempo `O(W n^{k-1} q)` asume bucles anidados; la implementación
Python materializa. [METAFORMAL] La cota es correcta para la especificación;
la implementación real tiene constante `n^k` en tiempo de construcción del
barrido cuando la habilita. Conviene decirlo.

---

## 2. Mejoras teóricas implementables en el algoritmo

Cada una: motivación, especificación precisa, coste, y qué teorema se
preserva. Todas son implementables sobre `hess_sat.py` sin romper el
contrato de sonoridad (verificación final sobre la CNF).

### 2.1 Delta incremental exacto para movimientos de orden k (corrección de un bug latente)

**Problema actual.** En `hess_maxlin`, un movimiento de orden k aplica k
flips y calcula `loc = state.unsat + sum(deltas)`. Esto es correcto
*porque* `flip` retorna el delta de `unsat` (peso insatisfecho lineal) y la
suma es aditiva. Pero hay un bug de contabilidad en la rama de aceptación
por empate y en la reversión:

- Rama de empate (`loc == glb`, no `< glb`): `state.unsat = loc` — correcto
  solo si `state.unsat` ya era el valor antes del movimiento. Pero tras
  aplicar k flips, `state.unsat` **ya** vale `unsat_prev + sum(deltas)` (el
  propio `flip` lo actualiza). Asignar `loc` es redundante pero inocuo. OK.
- Reversión (`loc > glb`): se rehacen los flips en orden inverso. Correcto.
- **Bug real**: en la rama `loc < glb` con `loc >= top` (acepta el movimiento
  pero no mejora `top`), se hace `state.unsat = loc` y se sigue. Correcto.
  Pero si `loc < glb` y `loc < top` y la variante es `classic`, no se
  reinicia `glb`, y el siguiente movimiento compara contra el `glb` viejo —
  eso es la semántica documentada. OK.

Tras auditar línea por línea, la aritmética de deltas es correcta. La
mejora propuesta es de *eficiencia y robustez*, no de corrección:

**Propuesta (delta por movimiento sin k flips).** Para un movimiento
`μ = (v_1,…,v_k)`, precalcular el multiconjunto de ecuaciones afectadas
`A(μ) = ⋃_i occ(v_i)` con multiplicidades, y evaluar
`Δ(μ) = Σ_{e∈A(μ)} (2s_e − 1) w_e · mult(e)` en `O(|A(μ)|)` sin mutar el
estado, aceptando o revirtiendo con un solo paso. Esto:
- elimina el coste de reversión (hoy `O(k·deg)` flips de vuelta);
- permite evaluar *todo* el vecindario de orden k contra un `glb` fijo antes
  de aplicar nada (barrido "steepest descent con evaluación pura"), lo que
  habilita 2.2.

**Teorema preservado**: el Lema ~\ref{lem:flip} se generaliza trivialemente
(linealidad del delta en la unión con multiplicidades). Terminación y
sonoridad no cambian. [DEMOSTRADO en el artículo; la generalización es
directa.]

### 2.2 Steepest-descent por barrido completo del vecindario (variante nueva)

Hoy la variante `inf` acepta el primer movimiento que mejora `glb` y
reinicia `glb` a ∞ (caminata). El artículo ya tiene `classic` (conservadora)
y `inf-break`. Falta una tercera regla con mejor comportamiento teórico
conocido: **steepest descent por barrido** — evaluar todo el vecindario de
orden k (con 2.1, coste `O(n^k · deg_max)` por barrido), aplicar el mejor
movimiento, repetir. Terminación: `U` decrece estrictamente, acotado por
`B`, luego ≤ `W` applicationes. Cota de trabajo:
`O(W · n^k · deg_max)`, peor constante que `inf` pero sin reinicios ni
re-muestreo, por lo que **la prueba de terminación del Teorema
~\ref{thm:termination} aplica sin cambios** (a diferencia de `inf` con
re-muestreo, véase 1.1). Implementable en ~30 líneas sobre `hess_maxlin`.

Estatus: [CONJETURA] de mejora empírica; [DEMOSTRADO] de terminación.

### 2.3 Umbral B como criterio de parada *dentro* del barrido, con verificación inmediata

Ya existe (`loc == instance.baseline` corta). Mejora: al detectar `loc == B`,
antes de retornar, ejecutar `Verify` sobre la CNF original *dentro* de
`hess_maxlin` pasando una referencia al evaluador CNF. Hoy la verificación
ocurre más arriba (`consider`), tras `polish_maxlin`, que puede tardar. En
instancias donde el modelo se alcanza en el pico del barrido, esto ahorra el
pulido completo. Coste: `O(L)` una sola vez. Sin impacto en teoría.

### 2.4 Poda por umbral en el barrido de orden k (branch-and-bound simple)

Con 2.1 (delta puro), un movimiento `μ` se descarta sin aplicar si
`U_actual + Δ(μ) ≥ glb` y la variante no lo requiere. En orden 2–3 esto poda
la mayoría del vecindario tras las primeras mejoras. Cota de trabajo se
mantiene `O(n^{k-1} q)` por barrido (peor caso), pero la constante cae
fuerte en la práctica. [CONJETURA] empírica; terminación intacta.

### 2.5 Reinicio con memoria de cláusulas insatisfechas (puente con la variante adaptativa)

La config `adaptive` incrementa pesos de cláusulas insatisfechas por
`b_best` (hasta 8). Pero `MaxLinInstance.from_cnf` se reconstruye **en cada
reinicio** con los pesos actualizados (`solve`, línea ~"instance =
MaxLinInstance.from_cnf(cnf, clause_weights)"), lo que es correcto pero
costoso (`3.8 ms` medido en `profile_out.txt` para n=100). Mejora teórica:
mantener la instância lineal una vez y actualizar solo los pesos de las
ecuaciones de las cláusulas repondadas, con delta incremental análogo al
Lema ~\ref{lem:flip} pero sobre pesos. La identidad
`score = Σ γ_C · 2^{K-1} · ind[C]` se preserva punto a punto porque los
pesos multiplican contribuciones por cláusula (Sección 4.6, "Pesos por
cláusula"). [DEMOSTRADO] la identidad; ganancia solo empírica.

**Advertencia teórica importante**: con `γ_C` adaptativos, `B` cambia
(`B = Σ (2^{|C|-1}−1) 2^{K−|C|} γ_C`). El artículo ya lo nota al decir que
"`U` no es comparable entre reinicios". Pero el código **sí** compara
`loc == instance.baseline` dentro de `hess_maxlin` tras reconstruir con
pesos nuevos — eso es correcto porque `baseline` se recalcula. Verificado:
`from_cnf` recalcula `baseline` con los pesos dados. OK, no hay bug, pero
conviene explicitarlo en el artículo: *el umbral B es específico de la
configuración de pesos vigente*.

### 2.6 WalkSAT: selección de cláusula por muestreo sesgado, no uniforme

Hoy `rng.choice(tuple(evaluator.unsat_set))` es uniforme sobre insatisfechas.
La literatura (WalkSAT de Selman, y GSAT+drop) muestra ventaja en sesgar
hacia cláusulas con menos literales "fáciles" de reparar o con menor grado
de variable. Propuesta implementable: mantener un contador por cláusula de
"antigüedad desde la última mejora" y muestrear con probabilidad
proporcional a `1 + age`. Coste `O(1)` por paso con un montículo perezoso o
`O(deg)` con recuento directo. [CONJETURA] de mejora; terminación intacta
(presupuesto finito de flips).

### 2.7 polish_cnf: la cola de vecinos puede perder optimalidad local — documentar, no "corregir"

`analisis_diff.py` check D compara `polish_cnf` nuevo (cola) vs original
(barrido completo) y reporta instancias con coste final distinto. El
docstring nuevo afirma "el punto final (maximo local) y por tanto la calidad
del resultado son los mismos que en el barrido completo". **Esto es falso en
general**: un máximo local por barrido completo (ningún flip individual
mejora) es un concepto distinto del alcanzado por una cola FIFO que encola
solo vecinos de variables mejoradas. La cola puede converger a un máximo
local *peor* que el barrido completo desde el mismo inicio, porque recorre
un subconjunto del espacio de mejoras. [VERIFICADO-COMPUTACIONAL: el propio
check D del workspace muestra discrepancias.]

**Acción**: corregir el docstring (la calidad *puede* diferir; es un
cambio de heurística, no una optimización semánticamente neutra), o
implementar el barrido completo como fallback cuando la cola agota sin
mejora y el evaluador aún tiene flips individuales negativos (coste
adicional acotado). Lo segundo es más honesto y barato.

### 2.8 portfolio_solve: las configs comparten semilla derivada pero no presupuesto adaptativo

`portfolio_configs` asigna `seed+0..+3` y `time_limit=remaining` al
portfolio, pero cada `solve` interno recibe el `remaining` completo sin
dividir entre configs. La primera config (`single`, rápida) puede comerse
el presupuesto y dejar a `orders`/`adaptive` con ~0. Propuesta: repartir
`remaining` proporcionalmente al coste histórico de cada config (bandit
simple, sin teoría necesaria), o al menos dar a `adaptive` (la que resolvió
`test.cnf` en 0.04 s según `run_out.txt`) un piso garantizado. [CONJETURA].

---

## 3. Revisión de los benchmarks del workspace

### 3.1 Lo que está bien

- `verify_fourier.py`: barrido exhaustivo de (A), (B), (C). [VERIFICADO-COMPUTACIONAL]
- `test_equivalence.py` / `test_equivalence_cnf.py`: equivalencia bit a bit
  original vs CSR. Diseño correcto.
- `benchmark_compare.py` / `benchmark_big.py`: oracle externo (slime),
  verificación independiente de modelos, reintentos con 4× tiempo para
  distinguir UNKNOWN-por-tiempo de bug. Buen diseño.
- `consistency_test.py`: prueba negativa (UNSAT nunca debe dar SAT). Correcta.
- `sign_test.py`: sign test bilateral. Adecuado para n=17.

### 3.2 Problemas metodológicos

**(a) `hash(seed)` en benchmarks.** `benchmark_compare.py`,
`benchmark_big.py`, `consistency_test.py` y `sign_test.py` usan
`hash(seed) % 10000` como semilla del portfolio. En Python ≥ 3.3, `hash` de
introducidos es determinista *dentro* de un proceso pero `hash(str)` varía
entre procesos por `PYTHONHASHSEED`. Como la semilla se pasa como `str`
(`f"{seed}-{name}"`), **los benchmarks no son reproducibles entre
ejecuciones** salvo que se fije `PYTHONHASHSEED`. El artículo afirma
reproducibilidad con semillas fijas. [METAFORMAL] Corrección: usar
`seed` entero directo o `zlib.crc32(seed.encode())`.

**(b) La tabla del artículo (686/686) no es reproducible desde este
workspace.** Depende de `slime.exe` y `hess_ksat.exe`, ausentes. Los
benchmarks del workspace (`bench_out.txt`, `bench_big_out.txt`) muestran
coberturas menores (4/10, 17/30) en otras familias de semillas. No hay
contradicción — son experimentos distintos — pero el artículo debe declarar
qué artefactos producen cada número. Hoy mezcla referencias a
`examples/run_examples.py`, `test_hess_sat.py`, `bin/hess_ksat.exe`, ninguno
presente.

**(c) `exp_out100.txt` muestra un falso-negativo no investigado.**
`rep=1 seed=50001 slime=SAT hess_sat=UNKNOWN`. El protocolo de
reintentos (4×) existe en `benchmark_compare.py` pero `experiment_sat.py`
no lo aplica. El artículo reporta 0 falsos negativos en su experimento de
1000 instancias; este script del workspace sí produce uno. O el artículo
usó reintentos (y debe decirlo) o su muestra difiere de la de estos
scripts. Aclarar.

**(d) `test_78.py` E2: la aserción `hmean >= mean` es débil.** Compara la
media de HESS contra la media de asignaciones aleatorias, pero HESS usa
`variant="inf"` con `rng` y sin `max_moves`, por lo que puede no terminar
en algunas instancias (ver 1.1). El test pasó hoy, pero no garantiza
terminación; añadir `max_moves` al llamar `hess_maxlin` en el test, o
documentar que es un test de calidad, no de terminación.

**(e) Falta benchmark de escalado.** Todas las instancias son n≤250,
m≤1000. La cota del artículo es `O(n^{k-1} m^2)`; un solo punto a
n=500–1000 (aunque sea UNKNOWN) validaría la tendencia. [CONJETURA] sobre
la extrapolación actual.

### 3.3 Sugerencia de benchmark mínimo reproducible (sin slime)

Añadir un script `bench_local.py` que:
1. genere instancias plantadas (`--planted-model`, el generador ya lo soporta)
   — SAT por construcción, sin oracle externo;
2. ejecute `portfolio_solve` con `PYTHONHASHSEED=0` fijado y semillas
   enteras directas;
3. verifique cada modelo con `verify_sat` y reporte cobertura/tiempo.

Esto hace el estudio del artículo reproducible *dentro* del workspace, sin
slime. Coste: ~40 líneas.

---

## 4. Observaciones formales menores al artículo

1. **Sección 4.4, regla (iii)**: "si ℓ = glb, el movimiento se acepta". En
   la implementación, la rama `else` (empate) hace `state.unsat = loc` sin
   actualizar `glb` ni `top`. Consistente con el pseudo-código. OK, pero
   conviene decir que el empate *acepta y conserva* glb (no lo baja), porque
   en `inf` con `glb=∞` tras mejora, un empate con ∞ no puede ocurrir; el
   comentario podría confundir.

2. **Teorema ~\ref{thm:termination}, prueba**: "Hay a lo sumo W+1 mejoras,
   contando la transición ∞→ℓ₁". Con la variante `inf` y re-muestreo
   (implementación real), `top` puede volver a ∞ en cada reinicio interno, y
   el argumento de "W+2 barridos" deja de aplicar. Ver 1.1. Esta es la
   corrección más importante del artículo.

3. **Corolario ~\ref{cor:objective}**: correcta. La caracterización de
   satisfacibilidad vía `U = W − 4m` es exacta. [DEMOSTRADO]

4. **Sección 6 (conversión)**: la prueba del Lema ~\ref{lem:conversion} es
   correcta y completa. [DEMOSTRADO]

5. **Tabla ~\ref{tab:clause}**: verificada contra `verify_fourier.py`
   (score por #verdaderos: 0→0, 1→4, 2→4, 3→4). [VERIFICADO-COMPUTACIONAL]

6. **Pesos adaptativos y B**: añadir una frase explícita: "B es función de
   los pesos vigentes; al cambiar γ_C se recalcula B antes de comparar U con
   B". El código lo hace (`from_cnf` recalcula), el artículo no lo dice.

---

## 5. Resumen de acciones priorizadas

| # | Acción | Tipo | Riesgo |
|---|--------|------|--------|
| 1 | Especificar el reinicio con re-muestreo en Algoritmo 1 y ajustar la prueba de terminación (o eliminar re-muestreo) | corrección formal | alto si se ignora |
| 2 | Corregir docstring de `polish_cnf` (la cola no preserva el máximo local del barrido completo) | honestidad | medio |
| 3 | Corregir docstring de `hess_sat.py` sobre la "garantía 3/4" | honestidad | medio |
| 4 | Retirar o etiquetar [MODELO] las filas geométricas de la Tabla ~\ref{tab:performance} (binarios ausentes) | reproducibilidad | alto |
| 5 | Sustituir `hash(str)` por semilla entera determinista en benchmarks | reproducibilidad | medio |
| 6 | Añadir `bench_local.py` con instancias plantadas (sin slime) | reproducibilidad | bajo |
| 7 | Implementar 2.1 (delta puro) + 2.2 (steepest descent) como variante `steepest` | mejora algoritmo | bajo |
| 8 | Explicitar "B depende de γ_C vigentes" en Sección 4.6 | claridad | bajo |
| 9 | Ampliar `verify_fourier.py` con test aleatorio grande (10^5 asignaciones, semilla fija) | verificación | bajo |
| 10 | Añadir punto de escalado n=500+ al estudio experimental | evidencia | bajo |

---

## 6. Preguntas abiertas

1. ¿La variante `inf-break` del artículo (reinicio de barrido *sin*
   re-muestreo) se midió alguna vez, o todos los experimentos usaron la
   versión con re-muestreo? La prueba de terminación depende de la respuesta.
2. ¿Existe en algún repositorio externo la implementación geométrica
   (Fiedler + mean width)? Si no, las filas correspondientes de la tabla
   deben retirarse.
3. El falso-negativo de `exp_out100.txt` (seed 50001, n=100): ¿se resolvió
   con reintentos en el experimento del artículo? El protocolo publicado no
   lo menciona.
4. ¿Se pretende que `hess_maxlin` con `rng` y sin `max_moves` Termine? Hoy
   no hay prueba. Si la respuesta es "no, siempre se llama con presupuesto",
   el contrato debe decirlo.
