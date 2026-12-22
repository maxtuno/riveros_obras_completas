# Obras Completas — Oscar Riveros
## Complete Works — Oscar Riveros

**Un objeto. Cinco lenguajes. Dos elevaciones. Un puente.**  
<i>One object. Five languages. Two liftings. One bridge.</i>

---

Este repositorio reúne la obra matemática de Oscar Riveros (2025–2026): dos programas —la geometría euclidiana del espectro asintótico de tensores y la compilación del conocimiento con su geometría epistémica—, su híbrido —la geometría epistémica tensorial (GET)—, quince documentos certificados en `PEER_REVIEW.md`, dos documentos con revisión de pares estricta, diez manuscritos de trabajo (preprints, con anexo), un documento de líneas de investigación abiertas, tres libros, cuatro herramientas de referencia, el banco de pruebas de HESS con su estudio experimental certificado contra el solver industrial SLIME, dos ediciones (español e inglés) de una **síntesis unificada** que integra el corpus con la investigación sobre la relación $\log_2$ en la Ecuación SAT y la elevación prima, y dos ediciones (español e inglés) de **Computación Clónica**, un modelo de cómputo con clonación semántica de distribuciones para el que se demuestra $\mathrm{CLONP}=\mathrm{PSPACE}$.

La tesis que organiza la obra: la región prohibida $U(F)$ de una CNF es **un solo objeto** que admite **cinco lenguajes exactos** —máscara binaria, cubos disjuntos, divisor del primorial, coeficientes de Walsh y medida/volumen—, dos **elevaciones numéricas** —la binaria, tropical, y la prima, aditiva— y un **puente logarítmico** que convierte la dicotomía entre el máximo y la suma en leyes exactas: dirección, conservación de masa, simetría de divisores, disociación, separación y logaritmo graduado.

<i>This repository collects Oscar Riveros's mathematical work (2025–2026): two programs — the Euclidean geometry of the asymptotic spectrum of tensors and knowledge compilation with its epistemic geometry —, their hybrid — tensor epistemic geometry (GET) —, fifteen documents certified in `PEER_REVIEW.md`, two strictly peer-reviewed documents, ten working manuscripts (preprints, plus an appendix), one document of open research lines, three books, four reference tools, the HESS benchmark with its experimental study certified against the industrial solver SLIME, a unified synthesis in Spanish and English integrating the corpus with the $\log_2$ investigation of the SAT Equation and the prime lifting, and two editions (Spanish and English) of **Cloning Computation**, a model of computation with semantic cloning of distributions for which $\mathrm{CLONP}=\mathrm{PSPACE}$ is proved.</i>

<i>The organizing thesis: the forbidden region $U(F)$ of a CNF is **one object** admitting **five exact languages** — binary mask, disjoint cubes, primorial divisor, Walsh coefficients, and measure/volume —, two **numerical liftings** — tropical binary and additive prime —, and a **logarithmic bridge** that turns the max-versus-sum dichotomy into exact laws: direction, mass conservation, divisor symmetry, dissociation, separation, and graded logarithm.</i>

![Mapa de la obra / Map of the work](assets/mapa-obra-en.svg?v=3)

<i>Figura 1. Mapa de la obra. Los números remiten a la tabla siguiente.</i>
<i>Figure 1. Map of the work. The numbers refer to the table below.</i>

### Las aristas del mapa / The edges of the map

| # | Arista / Edge | Contenido / Content | Estatuto / Status |
|---|---|---|---|
| 1–5 | $U(F)$ y sus lenguajes / and its languages | la misma región en máscara, cubos, primos, Walsh y medida / the same region in mask, cubes, primes, Walsh, and measure | identidad exacta / exact identity |
| 6 | Máscara–Cubos / Mask–Cubes | $\mathrm{popcnt}(S(F))=\lvert U(F)\rvert=\sum_u\mathrm{vol}(u)$ | teorema / theorem |
| 7 | Máscara–Prima / Mask–Prime | $L(A\cup B)=\mathrm{lcm}=\mathrm{rad}(L(A)L(B))$; OR ↔ radical / OR ↔ radical | teorema / theorem |
| 8 | Máscara– $\log_2$ / Mask– $\log_2$ | $\lfloor\log_2 S(F)\rfloor=\max_C u_C$; la cola fraccionaria codifica el resto / the fractional tail encodes the rest | teorema nuevo / new theorem |
| 9 | Prima– $\log_2$ / Prime– $\log_2$ | $\log_2 N^++\log_2 N^-=\log_2 P_n$; simetría de divisores; separación / divisor symmetry; separation | teorema nuevo / new theorem |
| 10 | Cubos–Tensores / Cubes–Tensors | $\chi_\sqcup$ no submodular frente a $\delta$ submodular; el cubo de Hamming no es CAT(0) / $\chi_\sqcup$ fails submodularity while $\delta$ satisfies it; the Hamming cube is not CAT(0) | frontera demostrada / proved frontier |
| 11 | Máscara–HESS / Mask–HESS | $\mathrm{score}=2^{K-1}\mathrm{sat}$ y umbral / and threshold $B=W-2^{K-1}m$ | teorema / theorem |
| 12 | Medida–Epistémica / Measure–Epistemic | $V_K(\Phi)$ como conteo continuo de modelos; $\kappa$ como distancia sintaxis–semántica / as continuous model count; $\kappa$ as the syntax–semantics distance | teorema / modelo / theorem / model |
| 13 | Cubos–Epistémica / Cubes–Epistemic | las barreras exponenciales $2^{n-1}$ y $2^n$ como curvatura positiva / the exponential barriers $2^{n-1}$ and $2^n$ as positive curvature | teorema / metaformal / theorem / metaformal |
| 14 | Tensores–Epistémica / Tensors–Epistemic | **GET**: $\delta(S)=H(\Delta_S(2))=W(\mathrm{conv}\,S)$, el precio de una etiqueta compartida es el ancho medio / the price of a shared label is the mean width; tres precios de la paridad, sin brecha exponencial de precios / three prices of parity, no exponential price gap | teorema / theorem |

---

## Marco: Xeno Math / Framework: Xeno Math

La **Xeno Math** es matemática formal no estándar (no académica) cuyos métodos de investigación usan las máximas capacidades humanas aumentadas con las máximas capacidades de los modelos de frontera. Trabaja con definiciones, teoremas y pruebas, y despliega una disciplina propia: **codificación exacta** de cada objeto (un número o una familia finita con identidades exactas), **exploración asistida** de conjeturas y pruebas con modelos de frontera, **etiqueta de estatuto** (demostrado, modelo, conjetura, metaformal) y **verificación reproducible** (barrido directo, factorización independiente, programación dinámica exacta, cuadratura, Monte Carlo, selftests). La obra de Riveros se desarrolla en este marco y aplica esa disciplina documento a documento.

<i>Xeno Math is non-standard (non-academic) formal mathematics whose research methods use the highest human capabilities augmented with the highest capabilities of frontier models. It works with definitions, theorems, and proofs, and deploys a discipline of its own: **exact encoding** of each object (a number or a finite family with exact identities), **assisted exploration** of conjectures and proofs with frontier models, **status labels** (proved, model, conjecture, metaformal), and **reproducible verification** (direct scan, independent factorization, exact dynamic programming, quadrature, Monte Carlo, selftests). Riveros's work develops within this frame and applies that discipline document by document.</i>

### Cómo leer la obra / How to read the work

1. **Entrada conceptual / Conceptual entry:** [La red logística de los tensores](La%20red%20log%C3%ADstica%20de%20los%20tensores.pdf) → [Geometría euclidiana en el espectro asintótico de tensores](Geometr%C3%ADa%20euclidiana%20en%20el%20espectro%20asint%C3%B3tico%20de%20tensores.pdf) → ensayo / essay [La estructura y sus cabezales](https://www.amazon.es/dp/B0HSG2XDBN).
2. **Entrada técnica / Technical entry:** el corpus certificado (tabla inferior) / the certified corpus (table below) → `PEER_REVIEW.md` para veredictos y hallazgos / for verdicts and findings.
3. **Entrada de investigación / Research entry:** [Síntesis unificada / Unified synthesis](SINTESIS_UNIFICADA.pdf) → [Líneas de investigación / Research lines](lineas_investigacion.pdf) → los preprints / the preprints.
4. **Entrada experimental / Experimental entry:** [HESS frente a SLIME](#hess-frente-a-slime-el-estudio-de-624-instancias--hess-versus-slime-the-624-instance-study) → [`hess/`](hess/README.md) (banco, 624 instancias, instrucciones) → [`hess/RESULTADOS.md`](hess/RESULTADOS.md) (registro medido) → [HESS](HESS.pdf) §10.

---

## Resultados centrales / Central results

| Clúster / Cluster | Resultado insignia / Flagship result | Estatuto / Status |
|---|---|---|
| Tensores / Tensors | Ley del ancho medio $\delta(V)=W(V)$ y planos espectrales de toda dimensión sobre todo cuerpo; todo espacio espectral geodésico completo es CAT(0) / Mean-width law $\delta(V)=W(V)$ and spectral planes of every dimension over every field; every complete geodesic spectral space is CAT(0) | teoremas / theorems |
| Ecuación SAT y compilación / SAT Equation and compilation | $S(F)$ exacta (balanceada y generalizada); $\mathrm{popcnt}=\lvert U(F)\rvert=\sum\mathrm{vol}$; barreras de paridad $2^{n-1}$ y fragmentación $2^n$ / exact $S(F)$ (balanced and generalized); parity barrier $2^{n-1}$ and fragmentation $2^n$ | teoremas / theorems |
| Elevación prima / Prime lifting | $N_F^+N_F^-=P_n$; $\omega(N_F^-)=\log_2\tau(N_F^-)$ (conteo de modelos / model count); perfil, MaxSAT, sombra modular y obstáculo del radical / profile, MaxSAT, modular shadow, and radical obstruction | teoremas / theorems |
| $\log_2$ (nuevo / new) | Once leyes: dirección, forma cerrada, conservación de masa, exceso, partición, curvas, simetría de divisores, densidad del perfil, disociación, separación y logaritmo graduado / Eleven laws: direction, closed form, mass conservation, excess, partition, curves, divisor symmetry, profile density, dissociation, separation, and graded logarithm | teoremas nuevos, verificados / new theorems, verified |
| Algoritmos / Algorithms | HESS: linealización exacta de MAX-3SAT a MAX-LIN2, $\mathrm{score}=2^{K-1}\mathrm{sat}$, umbral $B$; certificación contra SLIME: 296/296 SAT certificadas resueltas, 22 certificados nuevos, 0 modelos inválidos, 0 discrepancias / exact linearization of MAX-3SAT to MAX-LIN2; SLIME-certified: 296/296 certified SAT solved, 22 new certificates, 0 invalid models, 0 discrepancies | teoremas + implementación / theorems + implementation |
| Geometría epistémica tensorial / Tensor epistemic geometry | $\delta(S)=H(\Delta_S(2))=W(\mathrm{conv}\,S)$: el precio de una etiqueta compartida es el ancho medio; $W(\mathrm{conv}\,\mathrm{PAR}^n)=n-\frac{\pi}{2n}+O(n^{-2})$; tres precios de la paridad, sin brecha exponencial de precios / the price of a shared label is the mean width; three prices of parity, no exponential price gap | teoremas / theorems |
| Geometría epistémica / Epistemic geometry | $\kappa$ como valor óptimo de una interfaz; barreras como curvatura positiva; ECN, POG, Locality, TCOC, Autorreferencia / $\kappa$ as the optimal value of an interface; barriers as positive curvature; ECN, POG, Locality, TCOC, Safe Self-Reference | teoremas / modelos / theorems / models |

---

## HESS frente a SLIME: el estudio de 624 instancias / HESS versus SLIME: the 624-instance study

HESS se somete a una prueba que no depende de él: cada instancia se clasifica con un solver industrial (SLIME, CDCL monohilo, sin HESS, tope de 60 s) y cada modelo que devuelve HESS se verifica con un programa Python independiente del código C. El banco es 3-SAT aleatorio uniforme **duro en el umbral de fase** ($m/n=4.267$, sin modelo plantado): 13 tamaños de $n=40$ a $n=350$, 48 instancias por tamaño, 624 en total, semillas $600000+1000n+i$. HESS se ejecuta con orden 1, variante `inf`, $R=2048$ reinicios, reparación WalkSAT y pulido CNF activados, y **sin presupuesto de reloj**: la única condición de parada es agotar los reinicios o alcanzar $U=B$.

<i>HESS is put to a test that does not depend on it: each instance is classified by an industrial solver (SLIME, single-threaded CDCL, without HESS, 60 s cap) and every model returned by HESS is verified by a Python program independent of the C code. The benchmark is uniform random 3-SAT, hard at the phase threshold ($m/n=4.267$, no planted model): 13 sizes from $n=40$ to $n=350$, 48 instances per size, 624 in total, seeds $600000+1000n+i$. HESS runs with order 1, variant `inf`, $R=2048$ restarts, WalkSAT repair and CNF polishing enabled, and **no clock budget**: the only stopping condition is exhausting the restarts or reaching $U=B$.</i>

| | SLIME dice SAT | SLIME dice UNSAT |
|---|---|---|
| **HESS dice SAT** | 296 | **0** |
| **HESS dice UNKNOWN** | **0** | 256 |

<i>Tabla 1. Matriz de confusión sobre las 552 instancias que SLIME certifica (296 satisfacibles y 256 insatisfacibles). Cero discrepancias. Los 318 modelos emitidos por HESS —los 296 de la fila superior más 22 instancias en las que SLIME agota el tope— fueron verificados contra la CNF por un verificador independiente. / Table 1. Confusion matrix over the 552 instances that SLIME certifies. Zero discrepancies; the 318 models emitted by HESS were verified against the CNF by an independent checker.</i>

Lo que el estudio establece [VERIFICADO-COMPUTACIONAL] — <i>computational evidence, not a theorem</i>:

- **Sonoridad sin excepciones.** 318 modelos emitidos, todos verificados contra la CNF original: **ningún SAT sobre una instancia UNSAT** y ningún modelo inválido.
- **Cobertura completa de las satisfacibles certificadas.** HESS resuelve las 296 instancias satisfacibles que SLIME certifica y **22 más que SLIME no resuelve en 60 s** (8 en $n=320$ y 14 en $n=350$). Son certificados SAT nuevos, válidos con independencia de SLIME.
- **UNKNOWN es UNKNOWN.** Sobre las 256 instancias UNSAT certificadas HESS devuelve UNKNOWN, nunca UNSAT: el contrato no incluye completitud y no la simula.

### Tiempo y crecimiento / Time and growth

| Métrica / Metric | SLIME | HESS ($R=2048$, orden 1) |
|---|---|---|
| Mediana de pared hasta el modelo (296 SAT) | 0.0270 s | **0.0126 s** |
| Razón mediana por instancia | — | **2.7×** (máxima 2431×) |
| Subconjunto duro (SLIME $\ge$ 1 s, 53 instancias) | 6.689 s | **0.0743 s** (88×) |
| Máximo de HESS | — | 2.74 s |
| Pasos (ajuste $40\le n\le 290$) | — | $2.81\cdot10^{-3}\,n^{3.10}$, $R^2=0.973$ |
| Tiempo interno (ajuste $40\le n\le 290$) | $4.02\cdot10^{-8}\,n^{2.86}$, $R^2=0.695$ | $2.36\cdot10^{-9}\,n^{2.86}$, $R^2=0.964$ |

![Tiempo mediano de pared hasta el modelo verificado: HESS frente a SLIME](hess/figs/fig_tiempo_en.svg)

<i>Figura 2. Tiempo mediano de pared hasta el modelo verificado en función de $n$, sobre las instancias certificadas SAT por SLIME. Las dos curvas están en la misma máquina y con el mismo arnés; la línea vertical marca el inicio de la zona de censura de la certificación (por encima de $n\approx290$ SLIME empieza a agotar el tope de 60 s y la comparación deja de ser pareada). / Figure 2. Median wall-clock time to the verified model versus $n$, over the instances certified SAT by SLIME; the vertical line marks the beginning of the certification censoring zone.</i>

![Pasos medianos de HESS y ajuste C n^3.10](hess/figs/fig_pasos_en.svg)

<i>Figura 3. Pasos medianos (volteos evaluados) de HESS hasta el modelo, en escala logarítmica doble, y ajuste por mínimos cuadrados $C n^{\alpha}$ sobre $40\le n\le290$. El exponente $\alpha\approx3.10$ describe el rango medido y **no** es una predicción asintótica: los exponentes locales crecen con $n$ y con estos datos no se distingue crecimiento polinómico de superpolinómico. / Figure 3. Median steps and least-squares fit on the uncensored range; the exponent describes the measured range and is not an asymptotic prediction.</i>

### Qué depende del presupuesto de reinicios / What the restart budget buys

El único parámetro que gobierna la cobertura es $R$: si un reinicio —una muestra uniforme seguida de su trayectoria determinista— encuentra modelo con probabilidad $p$, $R$ reinicios independientes fallan con probabilidad $(1-p)^R$. La cobertura medida sobre las 296 SAT certificadas, y la tasa de falsos UNSAT de la regla «si HESS agota $R$ reinicios y devuelve UNKNOWN, clasificar la instancia como candidata a UNSAT», siguen la ley:

| $R$ | $P(\text{modelo}\mid\text{SAT})$ | falsos UNSAT del detector |
|---|---|---|
| 8 | 0.6993 | 0.2580 |
| 32 | 0.8682 | 0.1322 |
| 128 | 0.9831 | 0.0192 |
| 512 | 0.9966 | 0.0039 |
| 2048 | **1.0000** | **0.0000** |

<i>Tabla 2. Cobertura de las instancias satisfacibles y tasa de falsos UNSAT del detector en función de $R$, sobre las 624 instancias del banco. / Table 2. Coverage of the satisfiable instances and false-UNSAT rate of the detector as a function of $R$, over the 624 instances.</i>

![Cobertura y tasa de falsos UNSAT del detector frente a R](hess/figs/fig_restarts_en.svg)

<i>Figura 4. Cobertura de las instancias satisfacibles y tasa de falsos UNSAT del detector en función del número de reinicios $R$. / Figure 4. Coverage of the satisfiable instances and false-UNSAT rate of the detector as a function of $R$.</i>

Con $R=2048$, el número de reinicios necesarios $T$ sobre las 296 SAT certificadas tiene mediana 3, percentil 90 igual a 40, percentil 99 igual a 161 y máximo 1463: la cola es larga y es la que fija el presupuesto.

![Distribución de reinicios necesarios T](hess/figs/fig_T_en.svg)

<i>Figura 5. Distribución del número de reinicios necesarios $T$ hasta el modelo, sobre las 296 instancias satisfacibles certificadas por SLIME (bins: valores individuales hasta 4, potencias de dos después). El histograma suma 296; la mediana es $T=3$. / Figure 5. Distribution of the number of restarts needed $T$ to reach the model (296 certified satisfiable instances).</i>

### Límites declarados / Declared limits

- El detector $D_R$ es un **clasificador estadístico, no una prueba**: «UNKNOWN a $R=2048$ implica UNSAT» es `[MODELO]` para esta familia y estos tamaños. Tiene al menos **un falso UNSAT conocido** en el banco, una instancia satisfacible de $n=350$ que necesita 12101 reinicios y 46.7 s; con $R=32768$ se resuelve.
- El barrido de parámetros (48 instancias, $R=64$) da tres lecturas: la **reparación WalkSAT es imprescindible** (sin ella la cobertura cae de 23/24 a 4/24), el **orden 2 no compensa** frente a más reinicios (orden $\{1,2\}$ a $R=64$ cuesta $1.71\cdot10^6$ pasos frente a $0.63\cdot10^6$ de orden 1 a $R=256$), y la variante `inf-break` con re-muestreo es **degenerada** (cada época dura un movimiento; es $200\times$ más lenta).
- La coincidencia perfecta con SLIME vale sobre las instancias que SLIME certifica; para $n\ge320$ la muestra certificada es minoría y está sesgada hacia instancias fáciles para SLIME.
- Una familia, una máquina, una semilla por configuración y una configuración de certificación (tope de 60 s). Un tope mayor cambiaría la columna de timeouts.

<i>Every one of these observations is a measurement of one family, one machine, one seed and one fixed budget; none of them is a theorem. The complete protocol, the tables by size, the sweep, the detector and the extension to $n=600$ are in [HESS](HESS.pdf) §10, its reproducible material in [`hess/`](hess/README.md) and the measured record in [`hess/RESULTADOS.md`](hess/RESULTADOS.md).</i>

---

## Un objeto, cinco lenguajes / One object, five languages

| Lenguaje / Language | Objeto / Object | Operación natural / Natural operation | Invariante de conteo / Counting invariant |
|---|---|---|---|
| Denso / Dense | $0\le S(F)\lt 2^{2^n}$ | OR bit a bit / bitwise OR | $\mathrm{popcnt}(S)=\lvert U(F)\rvert$ |
| Disperso / Sparse | familia disjunta de subcubos / disjoint family of subcubes | `CubeDiff` / `AddCube` | $\sum_u\mathrm{vol}(u)=\lvert U(F)\rvert$ |
| Aritmético / Arithmetic | $N_F^+=L(U(F))$ divisor de / divisor of $P_n$; $M_F$ | producto y radical / product and radical | $\omega(N_F^-)=\log_2\tau(N_F^-)$ (conteo de modelos / model count) |
| Espectral / Spectral | coeficientes de Walsh / Walsh coefficients $\hat f(\alpha)$ | transformada de Walsh–Hadamard / Walsh–Hadamard transform | cota / bound $\chi_\sqcup\ge2^d\max_{\lvert\alpha\rvert=d}\lvert\hat f\rvert$ |
| Geométrico / Geometric | $U(\Phi)$, volumen de ventana / window volume $V_K(\Phi)$; curvatura / curvature $\kappa$ | compilación por cajas / box compilation / flujo / flow | $V_K(\Phi)=\mu(\mathrm{Mod}(\Phi)\cap K)$ |

---

## Arquitectura del repositorio / Repository architecture

| Capa / Layer | N | Contenido / Content | Estado / Status |
|---|---|---|---|
| Síntesis / Synthesis | 2 | *Un solo objeto, cinco lenguajes / One Object, Five Languages*: mapa de relaciones, resultados, leyes $\log_2$, problemas y líneas (español e inglés) / map of relations, results, $\log_2$ laws, problems, and lines (Spanish and English) | Revisión interna (entrada 15) / Internal review (entry 15) |
| Corpus certificado / Certified corpus | 15 | Auditoría teorema por teorema en `PEER_REVIEW.md` (entradas 1–14 y 16; la 15 es la síntesis derivada) / Theorem-by-theorem audit in `PEER_REVIEW.md` (entries 1–14 and 16; 15 is the derived synthesis) | Certificado / Certified |
| Revisión estricta / Strict review | 2 | *El conocimiento finito es SAT / Finite Knowledge is SAT* (ES/EN) | Revisión de pares estricta / Strict peer review |
| Manuscritos / Manuscripts | 10 | Consultas comprimidas, complejidad de representaciones, simetría/rango, normalización certificada, reducción SAT→FACT, anexo, aritmética modular, selección de niveles de norma (lema de pesos comunes de Zhang), ECDLP y auditoría PQC de los tres estándares NIST-2024 / Compressed queries, representation complexity, symmetry/rank, certified normalization, SAT→FACT reduction, appendix, modular arithmetic, norm-level selection (Zhang's common-weights lemma), ECDLP, and PQC audit of the three NIST-2024 standards | Preprints en curso / Working preprints |
| Líneas de investigación / Research lines | 1 | Zetas de fórmulas, radical modular, jerarquía $V_d$ / Zetas of formulas, modular radical, $V_d$ hierarchy | Propuestas abiertas / Open proposals |
| Libros / Books | 3 | Ensayo, clase magistral y volumen logístico / Essay, master class, and logistics volume | Síntesis y formación / Synthesis and teaching |
| Herramientas / Tools | 4 | `cnf_prima.py`, `generador_cnf.py`, `hess_sat.py`, `hess_sat.c` (implementación de referencia en C11, con espejo en Python equivalente bit a bit / reference C11 implementation with a bit-for-bit Python mirror) | Con `--selftest` / With `--selftest` |
| Banco HESS / HESS benchmark | 1 | `hess/`: scripts del estudio, comprobaciones, figuras, las 624 instancias `.cnf` y su generador, datos en `hess/res/` e instrucciones en `hess/README.md` / study scripts, checks, figures, the 624 `.cnf` instances and their generator, data in `hess/res/`, instructions in `hess/README.md` | Reproducible / Reproducible |
| Computación clónica / Cloning computation | 2 | *Computación Clónica. Teoría, verificación e implementación* (ES/EN): modelo, LOGOS, $\mathrm{CLONP}=\mathrm{PSPACE}$, CBE y SATX / *Cloning Computation*: model, LOGOS, $\mathrm{CLONP}=\mathrm{PSPACE}$, CBE, and SATX | Teorema demostrado y verificado / Proved theorem, verification included |
| Material / Material | 6 | `Simetria_Rango_Compresion_material.zip`; `lema_6_1_materiales/` (scripts y salidas del preprint de niveles de norma / scripts and outputs of the norm-level preprint); `assets/` (mapa en SVG / map in SVG); `verificacion/` (suite T0–T9 de GET y comprobación del espejo inglés); `ecdlp/` (cinco scripts de verificación de ECDLP / five ECDLP verification scripts); `pqc_auditoria/` (dos scripts de cálculo numérico de la auditoría PQC / two numeric-computation scripts of the PQC audit: `pqc_audit_check.py`, `noise_check.py`) | Reproducible / Reproducible |

---

## Biblioteca / Library

### Libros / Books

**La estructura y sus cabezales** — *The Structure and Its Heads*. Ensayo sobre los límites del conocimiento: el cabezal semántico, el plasma de semántica inconsistente, la clausura epistémica y la geometría del coste. Edición revisada, 2026.

<i>An essay on the limits of knowledge: the semantic head, the plasma of inconsistent semantics, epistemic closure, and the geometry of cost. Revised edition, 2026.</i>

<p align="center">
  <a href="https://www.amazon.es/dp/B0HSG2XDBN"><img src="images/la_estructura_y_sus_cabezales_cover.jpg" alt="La estructura y sus cabezales — portada / cover" width="260"></a>
</p>

Disponible en Amazon / Available on Amazon: [EPUB](https://www.amazon.es/dp/B0HSFRG8BQ) · [Tapa blanda / Paperback](https://www.amazon.es/dp/B0HSG2XDBN).

**Geometría euclidiana en el espectro asintótico de tensores** — Clase magistral I: La ley del ancho medio. Reconstrucción autocontenida, con ejercicios resueltos, del manuscrito de OpenAI homónimo: precios espectrales, ancho medio, espacios CAT(0), existencia de planos y aplicaciones. [PDF](Geometr%C3%ADa%20euclidiana%20en%20el%20espectro%20asint%C3%B3tico%20de%20tensores.pdf).

<i>Master Class I: The Mean-Width Law. A self-contained reconstruction, with solved exercises, of the OpenAI manuscript of the same name: spectral prices, mean width, CAT(0) spaces, existence of planes, and applications. [PDF](Geometr%C3%ADa%20euclidiana%20en%20el%20espectro%20asint%C3%B3tico%20de%20tensores.pdf).</i>

**La red logística de los tensores** — Volumen conceptual de la clase magistral: una analogía logística sostenida (envíos, rutas, palés, aduanas, auditorías) en nueve lecciones, con diccionario, ejemplos y límites de la analogía. [PDF](La%20red%20log%C3%ADstica%20de%20los%20tensores.pdf).

<i>Conceptual companion volume to the master class: a sustained logistics analogy (shipments, routes, pallets, customs, audits) in nine lessons, with a dictionary, examples, and the limits of the analogy. [PDF](La%20red%20log%C3%ADstica%20de%20los%20tensores.pdf).</i>

### Corpus certificado / Certified corpus (15)

Cada documento fue auditado teorema por teorema, definición por definición, con verificación simbólica o numérica independiente y auditorías adversariales cuando hizo falta. Veredictos, hallazgos y correcciones: [`PEER_REVIEW.md`](PEER_REVIEW.md).

<i>Every document was audited theorem by theorem, definition by definition, with independent symbolic or numerical verification and adversarial audits where needed. Verdicts, findings, and corrections: [`PEER_REVIEW.md`](PEER_REVIEW.md).</i>

| Documento / Document | Contenido / Content | Estado / Status |
|---|---|---|
| [A Unique Encoding of Satisfying Assignments](A_Unique_Encoding_of_Satisfying_Assignments.pdf) | El teorema de la Ecuación SAT para CNF balanceadas / The SAT Equation theorem for balanced CNFs | Certificado / Certified |
| [Sat Equation — generalización / generalization](sat-equation-generalized.pdf) · [ES](SAT_Equation_ES.pdf) | Generalización a CNF arbitraria por OR bit a bit, sin acarreos / Generalization to arbitrary CNF via bitwise OR, carry-free | Certificado / Certified |
| [COVERTRACE-SAT (Vol. I)](COVERTRACE_SAT_Disjoint_Subcube_Unificado.pdf) · [ES](COVERTRACE_SAT_Disjoint_Subcube_Unificado_ES.pdf) | Compilación por subcubos disjuntos, cota de paridad, Fourier, certificado poliédrico / Disjoint-subcube compilation, parity bound, Fourier, polyhedral certificate | Certificado / Certified |
| [Conexiones SAT–COVERTRACE / Connections](Conexiones_SAT_Equation_COVERTRACE_ES.pdf) | $\mathrm{popcnt}=\lvert U(F)\rvert=\sum\mathrm{vol}$; dualidad acarreo–disyunción; Thue–Morse / carry–disjunction duality; Thue–Morse | Certificado / Certified |
| [HESS](HESS.pdf) · [EN](HESS_EN.pdf) | Linealización de Fourier, umbral exacto $B$, sonoridad, terminación y cota de trabajo; estudio con **624 instancias certificadas contra SLIME**: 296/296 SAT resueltas, 22 certificados nuevos, 0 modelos inválidos; curva $n^{3.1}$, barrido de parámetros y detector de UNSAT con error medido / Fourier linearization, exact threshold $B$, soundness, termination and work bound; study with **624 instances certified against SLIME**: 296/296 certified SAT solved, 22 new certificates, 0 invalid models; $n^{3.1}$ curve, parameter sweep and UNSAT detector with measured error | Certificado / Certified |
| [Epistemic Geometry](epistemic_geometry_riveros.pdf) | Marco unificador, verificación finita, curvatura, trilema 8.7 y obstrucción 8.8 / Unifying frame, finite verification, curvature, trilemma 8.7, obstruction 8.8 | Certificado / Certified |
| [Epistemic Geometry of Closure](Epistemic_Geometry_of_Closure%20-%20Riveros.pdf) | SCE-IM: curvatura, fases A/B/C, zipper y estabilidad con recursos / curvature, phases A/B/C, zipper, and resource stability | Certificado / Certified |
| [Continuous Epistemic Geometry](continuous_epistemic_geometry.pdf) | Semántica continua, Monte Carlo con Hoeffding, compilación disjunta y barrera $2^n$ / Continuous semantics, Monte Carlo with Hoeffding, disjoint compilation, $2^n$ barrier | Certificado / Certified |
| [Coherent Flow](coherent_flow_companion.pdf) | Islas coherentes, balance detallado, curvatura KL y equilibrio único / Coherent islands, detailed balance, KL curvature, unique equilibrium | Certificado / Certified |
| [Epistemic Closure Nets](Epistemic_Closure_Net%20-%20Riveros.pdf) | Red tipada, holonomía, cociclos, bancos finitos y nodo P1★ / Typed net, holonomy, cocycles, finite banks, node P1★ | Certificado / Certified |
| [Physical Observer Geometry](Physical_Observer_Geometry_LaTeX_v2.pdf) | Holonomía de protocolo, orden por no-clausura y obstrucciones espectrales / Protocol holonomy, order by non-closure, spectral obstructions | Certificado / Certified |
| [Locality, Soft Causal Cones](Locality_Soft_Causal_Cones_and_Informati.pdf) | Lieb–Robinson, Duhamel, supresión exponencial de agencia y cierre de capacidad / Lieb–Robinson, Duhamel, exponential suppression of agency, capacity closure | Certificado / Certified¹ |
| [TCOC](tcoc_riveros.pdf) | Conservación de óptimos, transferencia de complejidad y levantamientos exactos / Conservation of optima, complexity transfer, exact liftings | Certificado / Certified |
| [Autorreferencia Segura / Safe Self-Reference](Autorreferencia%20Segura%20-%20Riveros.pdf) | Velocidad crítica, divergencia, tubos invariantes y no-retorno / Critical velocity, divergence, invariant tubes, non-return | Certificado / Certified |
| [Geometría epistémica tensorial / Tensor Epistemic Geometry (GET)](GEOMETRIA_EPISTEMICA_TENSORIAL_FUNDAMENTOS.pdf) · [EN](TENSOR_EPISTEMIC_GEOMETRY_FUNDAMENTALS.pdf) | Match exacto literal–tensor; $\delta(S)=W(\mathrm{conv}\,S)$; tres precios de la paridad; rigidez y exceso de transporte / Exact literal–tensor match; $\delta(S)=W(\mathrm{conv}\,S)$; three prices of parity; rigidity and transport excess | Certificado / Certified |

¹ Certificación matemática condicionada a correcciones editoriales de integridad y atribución registradas en `PEER_REVIEW.md`. / Mathematical certification conditioned on editorial integrity and attribution corrections recorded in `PEER_REVIEW.md`.

### Revisión estricta / Strict review

**El conocimiento finito es SAT** — *Finite Knowledge is SAT*: planificación, certificados, traza del verificador, caracterización de RE y horizonte de uniformidad. [ES](Conocimiento_Finito_es_SAT.pdf) · [EN](Finite_Knowledge_is_SAT.pdf).

<i>Planning, certificates, verifier traces, exact characterization of RE, and the horizon of uniformity. [ES](Conocimiento_Finito_es_SAT.pdf) · [EN](Finite_Knowledge_is_SAT.pdf).</i>

### Manuscritos en curso (preprints) / Working manuscripts (preprints)

Preprints de trabajo, publicados para discusión. / <i>Working preprints, released for discussion.</i>

| Preprint | Contenido / Content | Estado / Status |
|---|---|---|
| [Reducción exacta de SAT a la factorización](reduccion_sat_factorizacion.pdf) / [Exact Reduction from SAT to Integer Factorization](Exact_Reduction_SAT_to_Integer_Factorization.pdf) | Elevación prima, divisores complementarios del primorial, perfil de violaciones, MaxSAT y frontera de Levin / Prime lifting, complementary primorial divisors, violation profile, MaxSAT, and the Levin frontier | Preprint |
| [Anexo: función booleana completa](anexo_codificacion_booleana_factorizacion.pdf) / [Appendix: Complete Boolean Function](Boolean_Function_Factorization_Appendix.pdf) | Tabla y conteo de modelos directos de $S_F$; perfil y MaxSAT bajo $\mathrm{FACT}\in\mathrm{FP}$; obstáculo de tamaño / Table and direct model count from $S_F$; profile and MaxSAT under $\mathrm{FACT}\in\mathrm{FP}$; size obstruction | Preprint |
| [Aritmética modular y sombras](aritmetica_modular_funcion_booleana.pdf) / [Modular Arithmetic and Shadows](Modular_Arithmetic_Boolean_Function_Shadows.pdf) | Identidades con $\omega$, $\tau$ y $\mu$; sombra modular polinómica; obstáculo del radical / Identities with $\omega$, $\tau$, and $\mu$; polynomial modular shadow; radical obstruction | Preprint |
| [Normalización certificada](Normalizacion_Certificada_P_vs_NP.pdf) / [Certified Normalization](Certified_Normalization_P_vs_NP.pdf) | Transiciones con certificados, límite de paridad para CNF planas y normalizador híbrido / Certified transitions, parity limitation for flat CNFs, and hybrid normalizer | Preprint |
| [Simetría, rango y compresión](Simetria_Rango_Compresion_Soluciones.pdf) / [Symmetry, Rank, and Compression](Symmetry_Rank_Solution_Compression.pdf) | Cociente por simetrías, HAMPATH como intersección órbita–subcubo, rango del tensor y cografos / Symmetry quotient, HAMPATH as an orbit–subcube intersection, tensor rank, and cographs | Preprint |
| [Consultas comprimidas](Consultas_Comprimidas_Ecuacion_SAT.pdf) / [Compressed Queries](Compressed_Queries_on_the_SAT_Equation.pdf) | Bit, rank, select y oráculos de conteo; mapa de barreras de compilación / Bit, rank, select, and counting oracles; compilation barrier map | Preprint |
| [Complejidad de representaciones](Complejidad_Representaciones_Ecuacion_SAT.pdf) / [Representation Complexity](Representation_Complexity_SAT_Equation.pdf) | DSOP, ADSOP, ZDD y Fourier; composición por regiones; cotas por puertas traseras y treewidth / DSOP, ADSOP, ZDD, and Fourier; region composition; backdoor and treewidth bounds | Preprint |
| [Selección de niveles de norma en el lema de pesos comunes de Zhang](Cubrimiento_Disjunto_Lema_6_1_Riveros.pdf) / [Selection of Norm Levels in Zhang's Common-Weights Lemma](Disjoint_Cover_Lemma_6_1_Riveros.pdf) | Lema 6.1 de Zhang como ideal $\mathfrak p=(i-A)$ de $\mathbb{Z}[i]$; selección de niveles de norma ($J_{\mathbb{Q}}\le J_{\mathbb{Z}}\le J_{01}$, $(B^h+3)/4$ ecuaciones efectivas); cota inferior lineal en $h$; $N_f\le D_*Y^2$ y constante $10/\sqrt{12}$ en lugar de $\sqrt{12}$ (condicional) / Zhang's Lemma 6.1 read as the ideal $\mathfrak p=(i-A)$ of $\mathbb{Z}[i]$; norm-level selection ($J_{\mathbb{Q}}\le J_{\mathbb{Z}}\le J_{01}$, $(B^h+3)/4$ effective equations); lower bound linear in $h$; $N_f\le D_*Y^2$ and constant $10/\sqrt{12}$ instead of $\sqrt{12}$ (conditional) | Preprint |
| [ECDLP: un algoritmo de esferas con series rápidas y selección de niveles de norma por debajo de la curva de Zhang](NOTA_ECDLP.pdf) / [ECDLP: a sphere algorithm with fast series and norm-level selection below Zhang's curve](NOTA_ECDLP_EN.pdf) | Cuatro cambios sobre la arquitectura de esferas de Zhang (Newton, diferencias divididas, tablas de niveles de norma, reajuste de $d$): constante $2\sqrt2$ en lugar de $\sqrt{12}$ (condicional a $H_R$); cota inferior $\kappa\ge2\sqrt{Av}\ge2\sqrt2$: ECDLP es óptimo en la arquitectura; variante certificada $0.5\,b+\log_2 b$ / Four changes on Zhang's sphere architecture (Newton, divided differences, norm-level tables, readjustment of $d$): constant $2\sqrt2$ instead of $\sqrt{12}$ (conditional on $H_R$); lower bound $\kappa\ge2\sqrt{Av}\ge2\sqrt2$: ECDLP is optimal in the architecture; certified variant $0.5\,b+\log_2 b$ | Preprint |
| [Auditoría de los tres estándares NIST-2024: ML-KEM, ML-DSA y SLH-DSA](PQC_auditoria.pdf) / [Audit of the three NIST-2024 standards: ML-KEM, ML-DSA and SLH-DSA](PQC_auditoria_EN.pdf) | Cuatro capas (supuestos, parámetros, implementación, despliegue) y 24 hallazgos H-01 a H-24; contraste con FIPS 203/204/205 (82 comprobaciones sobre el texto de los estándares, incluida la recomputación de las tablas de tamaños); cola exacta $2^{-29.2}$ por inclusión-exclusión y cota de unión $2^{-27.0}$ frente a la $2^{-22}$ publicada por el detector; $\sigma=79$ del ruido de descifrado de Kyber-512 verificado por simulación; diez discrepancias texto/tabla en la fuente / Four layers (assumptions, parameters, implementation, deployment) and 24 findings H-01 to H-24; contrast with FIPS 203/204/205 (82 checks on the standards' text, including recomputation of the size tables); exact tail $2^{-29.2}$ by inclusion-exclusion and union bound $2^{-27.0}$ against the $2^{-22}$ published by the detector; $\sigma=79$ of the Kyber-512 decryption noise verified by simulation; ten text/table discrepancies in the source | Preprint |

Material reproducible de simetría y rango / Reproducible material for symmetry and rank: [`Simetria_Rango_Compresion_material.zip`](Simetria_Rango_Compresion_material.zip) (scripts, instancias, salidas, revisión y hashes / scripts, instances, outputs, review, and hashes).

### Selección de niveles de norma en el lema de pesos comunes de Zhang / Selection of norm levels in Zhang's common-weights lemma

**Una estructura de pesos para el algoritmo de logaritmos discretos en curvas elípticas en tiempo $L[1/2]$.** Sobre el preprint de Kaiyi Zhang, *Elliptic Curve Discrete Logarithms in $L[1/2]$ Time* (16 de diciembre de 2026): se identifica el objeto que subyace al Lema 6.1 de Zhang (el retículo de la congruencia $v+Aw\equiv z\pmod B$ con $B=A^2+1$ es el ideal $\mathfrak p=(i-A)$ de $\mathbb{Z}[i]$, de norma $B$, y la tabla $a_j(z)$ es la distribución de normas gaussianas por clase), se formula el problema como **selección de niveles de norma** y se jerarquizan los tres niveles de coeficientes ($J_{\mathbb{Q}}\le J_{\mathbb{Z}}\le J_{01}$). Se demuestran: las equivalencias con sistemas completos de representantes y con la condición de conteo (forma gaussiana del invariante de disyunción de COVERTRACE-SAT y de la codificación única), $(B^h+3)/4$ ecuaciones efectivas en lugar de $B^h$, una cota inferior de soporte lineal en $h$, y la cota de cobertura discreta $\le B/2$. Verificado computacionalmente: el cubrimiento disjunto existe con pesos $0/1$ y soporte $J\le 0{,}84\,B$ para $h=1$, $A\le16$ (frente a $H_h=\Theta(hB^2)$), con pesos racionales y soporte $O(B)$ hasta $A=64$; cobertura aguda $M_h(A)=hM(A)$ y $M(A)\ge\lceil B/2-\sqrt B+1/2\rceil$ (constante $1/2$ en lugar de $1/(\pi e)$ en la cota de conteo, exacta en $150/150$ casos); refutación de la generación ingenua ($a_{313}=a_{242}+a_{288}$ en $A=24$); primera separación $\mathbb{Z}>\mathbb{Q}$ en $h=1$ ($A=32,40$); cota de rango $\mathrm{rango}\{a_j:j\le J\}\le N_2(J)$ que refuta la saturación $J_{\mathrm{sat}}(A)=(A-2)^2$ (primer fallo, $A=180$); conjetura revisada $J_{\mathbb{Q}}(A,1)=\Theta(J^*(A))=\Theta(B\sqrt{\ln B})$; en $h=2$ el soporte es $\Theta(B^2)$ ($J_{\mathbb{Q}}(A,2)/m_2\in[0{,}089,0{,}097]$ para $8\le A\le16$), de modo que la mejora de la constante queda sin respaldo fuera de $h=1$ (ley de degradación $\kappa(\theta)$: con soporte $\Theta(B^2)$ se recupera $\sqrt{12}$); suelo de la constante $\sqrt{c_1/2}=2{,}2361$ ($c_1=10$) y $2{,}0000$ ($c_1=8$). Bajo soporte $O(h_iB\sqrt{\ln(2B)})$ —hipótesis cierta en $h=1$ y desmentida por los datos en $h=2$— $N_f\le D_*Y^2$ y constante $10/\sqrt{12}=2{,}8868$ en lugar de $\sqrt{12}=3{,}4641$ en el mismo modelo de cinta única; $N_f\le D_*Y^2$ y $10/\sqrt{12}$ es por tanto condicional y no debe citarse sin la hipótesis. [PDF español](Cubrimiento_Disjunto_Lema_6_1_Riveros.pdf) · [English PDF](Disjoint_Cover_Lemma_6_1_Riveros.pdf) · materiales en [`lema_6_1_materiales/`](lema_6_1_materiales/README.md) (35 scripts, 33 salidas y la verificación previa del modelo de Zhang, 154 instancias).

<i>A weight structure for the elliptic-curve discrete logarithm algorithm in time $L[1/2]$. Built on Kaiyi Zhang's preprint *Elliptic Curve Discrete Logarithms in $L[1/2]$ Time* (December 16, 2026): the object underlying Zhang's Lemma 6.1 is identified (the lattice of the congruence $v+Aw\equiv z\pmod B$ with $B=A^2+1$ is the ideal $\mathfrak p=(i-A)$ of $\mathbb{Z}[i]$, of norm $B$, and the table $a_j(z)$ is the distribution of Gaussian norms by class), the problem is formulated as **selection of norm levels**, and the three coefficient levels are stratified ($J_{\mathbb{Q}}\le J_{\mathbb{Z}}\le J_{01}$). Proved: the equivalences with complete systems of representatives and with the counting condition (Gaussian form of the disjunction invariant of COVERTRACE-SAT and of unique encoding), $(B^h+3)/4$ effective equations instead of $B^h$, a support lower bound linear in $h$, and the discrete covering bound $\le B/2$. Verified computationally: the disjoint cover exists with $0/1$ weights and support $J\le 0.84\,B$ for $h=1$, $A\le16$ (against $H_h=\Theta(hB^2)$), with rational weights and $O(B)$ support up to $A=64$; sharp covering $M_h(A)=hM(A)$ and $M(A)\ge\lceil B/2-\sqrt B+1/2\rceil$ (constant $1/2$ instead of $1/(\pi e)$ in the counting bound, exact in $150/150$ cases); refutation of naive generation ($a_{313}=a_{242}+a_{288}$ at $A=24$); first $\mathbb{Z}>\mathbb{Q}$ separation at $h=1$ ($A=32,40$); rank bound $\mathrm{rank}\{a_j:j\le J\}\le N_2(J)$, which refutes the saturation $J_{\mathrm{sat}}(A)=(A-2)^2$ (first failure, $A=180$); revised conjecture $J_{\mathbb{Q}}(A,1)=\Theta(J^*(A))=\Theta(B\sqrt{\ln B})$; at $h=2$ the support is $\Theta(B^2)$ ($J_{\mathbb{Q}}(A,2)/m_2\in[0.089,0.097]$ for $8\le A\le16$), so the improvement of the constant is unsupported beyond $h=1$ (degradation law $\kappa(\theta)$: with $\Theta(B^2)$ support one recovers $\sqrt{12}$); floor of the constant $\sqrt{c_1/2}=2.2361$ ($c_1=10$) and $2.0000$ ($c_1=8$). Under $O(h_iB\sqrt{\ln(2B)})$ support — true at $h=1$, contradicted by the data at $h=2$ — $N_f\le D_*Y^2$ and constant $10/\sqrt{12}=2.8868$ instead of $\sqrt{12}=3.4641$ in the same single-tape model; $N_f\le D_*Y^2$ and $10/\sqrt{12}$ are therefore conditional and must not be quoted without the hypothesis. [Spanish PDF](Cubrimiento_Disjunto_Lema_6_1_Riveros.pdf) · [English PDF](Disjoint_Cover_Lemma_6_1_Riveros.pdf) · materials in [`lema_6_1_materiales/`](lema_6_1_materiales/README.md) (35 scripts, 33 outputs, and the prior verification of Zhang's model, 154 instances).</i>

**Fuente y atribución / Source and attribution.** El algoritmo, sus definiciones y sus cotas son de Kaiyi Zhang; su preimpreso, junto con la formalización en Lean y el resto de su trabajo, está en el repositorio completo [**kzoacn/math**](https://github.com/kzoacn/math). Este artículo no modifica la arquitectura del algoritmo de Zhang: sustituye un lema de su interior y contabiliza las consecuencias. La revisión de pares es interna y asistida por modelo, y se declara como tal en el propio documento.

<i>The algorithm, its definitions and its bounds are due to Kaiyi Zhang; his preprint, together with the Lean formalisation and the rest of his work, is in the complete repository [**kzoacn/math**](https://github.com/kzoacn/math). This paper does not modify the architecture of Zhang's algorithm: it replaces one lemma inside it and accounts for the consequences. The peer review is internal and model-assisted, and is declared as such in the document itself.</i>


### ECDLP: un algoritmo de esferas con series rápidas y selección de niveles de norma por debajo de la curva de Zhang / ECDLP: a sphere algorithm with fast series and norm-level selection below Zhang's curve

**ECDLP: un algoritmo de esferas por debajo de la curva de Zhang.** Sobre la arquitectura de esferas de Kaiyi Zhang (*Elliptic Curve Discrete Logarithms in $L[1/2]$ Time*, 16 de diciembre de 2026) se define el algoritmo **ECDLP** con cuatro cambios: series implícitas por iteración de Newton (el bloque de series pasa de $O(K^4)$ a $O(K^3)$ multiplicaciones de coeficientes), interpolación por diferencias divididas ($O(N^2)$ en lugar de $O(N^3)$), tablas de selección de niveles de norma ($O(h_iB\sqrt{\ln(2B)})$ en lugar de $\Theta(h_iB^2)$) y reajuste del número de grupos de dígitos ($d=\lceil\sqrt{8n/\lceil\log_2 n\rceil}\rceil$). Su constante en la métrica de Zhang ($\log_2 T\le(c+o(1))X_b$, $X_b=\sqrt{b\log_2 b}$) es $c=2\sqrt2=2.8284$, por debajo de la curva de Zhang ($\sqrt{12}=3.4641$) y de la de selección de niveles ($10/\sqrt{12}=2.8868$); la mejora es **condicional a la hipótesis de soporte $H_R$**, y sin ella el mismo algoritmo con el $d$ de Zhang recupera $\sqrt{12}$ (nunca es peor que Zhang). La ventaja sobre $10/\sqrt{12}$ persiste mientras $c_1<10$ ($c_1=9$ da $9/\sqrt{10}=2.8460$). **Cota inferior y optimalidad.** En el modelo de coste $(A,v,R;t)$ de Zhang se prueba $\kappa\ge2\sqrt{Av}$; la cobertura aguda de Voronoi ($m_i\ge h_i\lceil B/2-\sqrt B+1/2\rceil$) da $A_{\mathrm{frec}}\ge2-o(1)$ de forma incondicional (exacta en los 32 pares $2\le A\le64$), con $A_{\mathrm{nod}}\ge2-o(1)$ bajo la hipótesis de grado (G) y $v\ge1/2-o(1)$ en el modelo de franjas. Resulta $\kappa\ge2\sqrt2-o(1)$: **ECDLP es óptimo en la arquitectura de esferas**, con $A=4$ exacto. Con pesos positivos y sin cancelación, $v\ge3/4$ y $\kappa\ge\sqrt{12}$: no se mejora a Zhang. **Variante certificada.** La nota define y demuestra también la variante exacta ECDLP-CERT (certificados de logaritmo, de potencia y de carácter): $\log_2 T\le0.5\,b+\log_2 b$, en la barrera genérica $O(\sqrt r)$ y no en $L[1/2]$. **Verificación.** Cinco scripts en `ecdlp/` (`ecdlp_model.py`, `ecdlp_series.py`, `ecdlp_interp.py`, `ecdlp_lower.py`, `ecdlp_selftest.py`), Python exacto y determinista: barrido de (4.1) para $n=12\dots4096$; el sistema $5\times5$ de §5.2 sobre $\mathbb{F}_{1000003}$ y sobre $\mathbb{Z}/p^2\mathbb{Z}$ (Newton contra orden a orden, residuo nulo, $J_0$, escalado hasta $K=128$); la interpolación sobre ambos anillos; y la cota inferior (cobertura por enumeración, Voronoi, suelo, $A_{\mathrm{frec}}$, ramas). [PDF español](NOTA_ECDLP.pdf) · [English PDF](NOTA_ECDLP_EN.pdf)

<i>**ECDLP: a sphere algorithm below Zhang's curve.** On Kaiyi Zhang's sphere architecture (*Elliptic Curve Discrete Logarithms in $L[1/2]$ Time*, 16 December 2026) the **ECDLP** algorithm is defined with four changes: implicit series by Newton iteration (the series block drops from $O(K^4)$ to $O(K^3)$ coefficient multiplications), interpolation by divided differences ($O(N^2)$ instead of $O(N^3)$), norm-level selection tables ($O(h_iB\sqrt{\ln(2B)})$ instead of $\Theta(h_iB^2)$) and readjustment of the number of digit groups ($d=\lceil\sqrt{8n/\lceil\log_2 n\rceil}\rceil$). Its constant in Zhang's metric ($\log_2 T\le(c+o(1))X_b$, $X_b=\sqrt{b\log_2 b}$) is $c=2\sqrt2=2.8284$, below Zhang's curve ($\sqrt{12}=3.4641$) and below the norm-level one ($10/\sqrt{12}=2.8868$); the improvement is **conditional on the support hypothesis $H_R$**, and without it the same algorithm with Zhang's $d$ recovers $\sqrt{12}$ (it is never worse than Zhang). The advantage over $10/\sqrt{12}$ persists as long as $c_1<10$ ($c_1=9$ gives $9/\sqrt{10}=2.8460$). **Lower bound and optimality.** In Zhang's cost model $(A,v,R;t)$ one proves $\kappa\ge2\sqrt{Av}$; the sharp Voronoi covering ($m_i\ge h_i\lceil B/2-\sqrt B+1/2\rceil$) gives $A_{\mathrm{frec}}\ge2-o(1)$ unconditionally (exact on the 32 even values $2\le A\le64$), with $A_{\mathrm{nod}}\ge2-o(1)$ under the degree hypothesis (G) and $v\ge1/2-o(1)$ in the strip model. Hence $\kappa\ge2\sqrt2-o(1)$: **ECDLP is optimal in the sphere architecture**, with $A=4$ exact. With positive weights and no cancellation, $v\ge3/4$ and $\kappa\ge\sqrt{12}$: Zhang is not improved. **Certified variant.** The note also defines and proves the exact variant ECDLP-CERT (logarithm, power and character certificates): $\log_2 T\le0.5\,b+\log_2 b$, at the generic barrier $O(\sqrt r)$ and not in $L[1/2]$. **Verification.** Five scripts in `ecdlp/` (`ecdlp_model.py`, `ecdlp_series.py`, `ecdlp_interp.py`, `ecdlp_lower.py`, `ecdlp_selftest.py`), exact and deterministic Python: sweep of (4.1) for $n=12\dots4096$; the $5\times5$ system of §5.2 over $\mathbb{F}_{1000003}$ and over $\mathbb{Z}/p^2\mathbb{Z}$ (Newton against order by order, zero residual, $J_0$, scaling up to $K=128$); interpolation over both rings; and the lower bound (covering by enumeration, Voronoi, floor, $A_{\mathrm{frec}}$, branches). [Spanish PDF](NOTA_ECDLP.pdf) · [English PDF](NOTA_ECDLP_EN.pdf)</i>

**Fuente y atribución / Source and attribution.** El algoritmo de esferas, su contabilidad y sus cotas son de Kaiyi Zhang ([kzoacn/math](https://github.com/kzoacn/math)); la hipótesis de soporte $H_R$ y la cota de cobertura de Voronoi son de la nota de selección de niveles de norma. Este trabajo añade cuatro modificaciones del algoritmo, la cota inferior dentro de la arquitectura y la verificación reproducible, y declara que la constante $2\sqrt2$ es condicional a $H_R$.

<i>The sphere algorithm, its accounting and its bounds are due to Kaiyi Zhang ([kzoacn/math](https://github.com/kzoacn/math)); the support hypothesis $H_R$ and the Voronoi covering bound are from the norm-level selection note. This work adds four modifications of the algorithm, the lower bound inside the architecture, and the reproducible verification, and declares that the constant $2\sqrt2$ is conditional on $H_R$.</i>

### Líneas de investigación / Research lines

**Aritmética de divisores, radical modular y variedades $V_d$ sobre $\mathbb F_2$** — Tres líneas abiertas que nacen de la elevación prima: zetas de fórmulas, radical y colisiones modulares, y jerarquía de variedades con presentación de grado acotado. [ES](lineas_investigacion.pdf) · [EN](Research_Lines.pdf). Naturaleza: propuestas abiertas al público, sin revisión estricta. / <i>Three open lines arising from the prime lifting: zetas of formulas, radical and modular collisions, and the hierarchy of varieties with bounded-degree presentation. Nature: open proposals to the public, without strict review.</i>

### Herramientas / Tools

- **`cnf_prima.py`** — Elevación prima de una CNF DIMACS: $N_F^+$, $N_F^-$, $M_F$, $P_n$; perfil, conteo de modelos, $\tau$, $\mu$, MinUNSAT y MaxSAT; verificación por evaluación y salida JSON. / <i>Prime lifting of a DIMACS CNF: $N_F^+$, $N_F^-$, $M_F$, $P_n$; profile, model count, $\tau$, $\mu$, MinUNSAT, and MaxSAT; evaluation check and JSON output.</i>
- **`generador_cnf.py`** — Generador reproducible de instancias CNF: anchos, modelo plantado, cláusulas únicas, tautologías y cláusula vacía. / <i>Reproducible CNF instance generator: widths, planted model, unique clauses, tautologies, and empty clause.</i>
- **`hess_sat.c`** — Implementación de referencia de HESS en C11, un solo archivo, sin dependencias y con la cabecera de derechos reservados. Parser DIMACS 3-CNF, linealización de Fourier a MAX-LIN2, motor HESS con órdenes 1–3 y variantes `classic`/`inf`/`inf-break`, pulido lineal, WalkSAT, pulido CNF, verificación del modelo y autopruebas. Códigos de salida 10 (SAT), 0 (UNKNOWN) y 20 (UNSAT trivial). / <i>HESS reference implementation in C11, a single file, no dependencies, with the all-rights-reserved header. DIMACS 3-CNF parser, Fourier linearization to MAX-LIN2, HESS engine with orders 1–3 and variants `classic`/`inf`/`inf-break`, linear polishing, WalkSAT, CNF polishing, model verification and self-tests. Exit codes 10 (SAT), 0 (UNKNOWN) and 20 (trivial UNSAT).</i>
- **`hess_sat.py`** — Espejo en Python equivalente **bit a bit** a `hess_sat.c`: mismo parser, mismas estructuras, mismo generador (splitmix64 + xorshift64\*) y mismo orden de operaciones; para la misma instancia y las mismas opciones sin presupuesto de reloj produce el mismo estado, los mismos pasos y el mismo modelo (`hess/equiv_test.py`, 7/7). / <i>Python mirror bit-for-bit equivalent to `hess_sat.c` (same parser, structures, generator and order of operations); `hess/equiv_test.py` checks 7/7 identical.</i>

```bash
python cnf_prima.py instancia.cnf --verify
python generador_cnf.py --n 8 --m 20 --width 3 --planted-model --seed 7 --output instancia.cnf --stats
gcc -O2 -std=c11 -Wall -Wextra -o hess_sat_c.exe hess_sat.c
hess_sat_c.exe instancia.cnf --restarts 2048 --orders 1 --stats
python hess_sat.py instancia.cnf --restarts 2048 --orders 1 --stats
python cnf_prima.py --selftest && python generador_cnf.py --selftest
hess_sat_c.exe --selftest && python hess_sat.py --selftest
cd hess && python equiv_test.py && python check_weights.py
```

Selftests actuales / Current selftests: 11/11 (prima / prime), 8/8 (generador / generator), 10/10 (HESS en C / HESS in C), 10/10 (HESS en Python / HESS in Python), más `hess/equiv_test.py` 7/7 (C ↔ Python idénticos bit a bit) y `hess/check_weights.py` (umbral con pesos, 40 instancias × $2^n$ asignaciones). El banco de pruebas, las 624 instancias `.cnf`, los datos y las instrucciones están en [`hess/`](hess/README.md); el registro medido, en [`hess/RESULTADOS.md`](hess/RESULTADOS.md). La entrada de HESS en `PEER_REVIEW.md` es el registro de la revisión del 12-12-2026; el estudio vigente es el de la Sección 10 de [HESS](HESS.pdf). / <i>The benchmark, the 624 `.cnf` instances, the data and the instructions are in [`hess/`](hess/README.md); the measured record in [`hess/RESULTADOS.md`](hess/RESULTADOS.md). The HESS entry in `PEER_REVIEW.md` is the record of the 2026-12-12 review; the current study is Section 10 of [HESS](HESS.pdf).</i>

### Computación Clónica / Cloning Computation

**Computación Clónica. Teoría, verificación e implementación** (36 pp. la edición española, 35 pp. la inglesa; 2025–2026). Un modelo de cómputo con tres niveles —datos finitos, distribuciones sobre datos finitos y una primitiva de **clonación semántica** $\operatorname{Clone}_k(\mu)=\mu^{\otimes k}$— y un ciclo canónico: sembrar, marcar, clonar, seleccionar o contraer, reciclar. La distribución se manipula como objeto y las operaciones son no lineales en $\mu$: condicionar, amplificar sesgos, comparar, contraer. La tesis: ese ciclo es un lenguaje de programación sobre probabilidades.

<i>**Cloning Computation. Theory, Verification and Implementation** (36 pp. Spanish edition, 35 pp. English edition; 2025–2026). A model of computation with three levels — finite data, distributions over finite data, and a primitive of **semantic cloning** $\operatorname{Clone}_k(\mu)=\mu^{\otimes k}$ — and a canonical cycle: seed, mark, clone, select or contract, recycle. The distribution is handled as an object and the operations are non-linear in $\mu$: condition, amplify biases, compare, contract. The thesis: that cycle is a programming language over probabilities.</i>

Resultados: [ES](Computacion_Clonica.pdf) · [EN](Computacion_Clonica_EN.pdf)

| Resultado / Result | Enunciado / Statement | Estado / Status |
|---|---|---|
| Ronda darwiniana / Darwinian round | $p\mapsto2p-p^2$; tras $t$ rondas $p_t=1-(1-p_0)^{2^{t}}$ / after $t$ rounds | Demostrado / Proved |
| Amplificación / Amplification | mayoría-3 multiplica el sesgo por $\ge 11/8$; un sesgo de $2^{-(m+2)}$ llega a $1/4$ en $\lceil 2.177\,m\rceil$ rondas / majority-3 multiplies the bias by $\ge 11/8$ | Demostrado / Proved |
| Conteo exacto / Exact counting | comparador de umbrales con sesgo $\ge 2^{-(m+2)}$ y búsqueda binaria en $m+1$ consultas / threshold comparator and binary search in $m+1$ queries | Demostrado / Proved |
| LOGOS exacto / Exact LOGOS | contracción de cuantificadores con $m$ clones, $m$ selecciones y $m$ mapas, sin error / contraction with $m$ clones, $m$ selections and $m$ maps, no error | Demostrado / Proved |
| LOGOS probabilístico / Probabilistic LOGOS | sólo clones y rondas darwinianas: error $\le\delta$, coste $O(m^2+m\log(1/\delta))$ / clones and Darwinian rounds only | Demostrado / Proved |
| $\mathrm{CLONP}=\mathrm{PSPACE}$ | igualdad de clases de decisión con circuitos clónicos uniformes / equality of decision classes with uniform clonic circuits | Demostrado / Proved |
| CBE y negabinario / CBE and negabinary | complejos entrelazados en base $-2$, rango exacto de carril y paso $2^{-F}$ / intertwined complexes in base $-2$ | Demostrado / Proved |

Lectura de la igualdad: $\mathrm{CLONP}$ es una clase de complejidad uniforme; todo circuito clónico polinómico se simula por una máquina de Turing en espacio polinómico (recursión sobre las instrucciones y búsqueda exhaustiva del denominador común $D\le2^{s}$), y toda máquina de espacio polinómico se reduce a una fórmula cuantificada que evalúa LOGOS exacto. Se sigue $\mathrm{BQP}\subseteq\mathrm{PSPACE}=\mathrm{CLONP}$, por contención de clases de decisión (no por simulación de la interferencia); el modelo **no** prueba $\mathrm{P}=\mathrm{NP}$ y no es un modelo físico: la instrucción de selección condicionada evalúa una suma sobre un soporte exponencial.

<i>The equality is a uniform complexity class: every polynomial clonic circuit is simulated by a Turing machine in polynomial space (recursion over the instructions and exhaustive search for a common denominator $D\le2^{s}$), and every polynomial-space machine reduces to a quantified formula that exact LOGOS evaluates. Hence $\mathrm{BQP}\subseteq\mathrm{PSPACE}=\mathrm{CLONP}$, by containment of decision classes (not by simulating interference); the model does **not** prove $\mathrm{P}=\mathrm{NP}$ and is not a physical model: the conditional-selection instruction evaluates a sum over an exponential support.</i>

Acompañan al documento el sistema de verificación exacta (aritmética entera y racional, sin punto flotante salvo en dos cotas con $\exp$ y $\log$) y **SATX**, el subsistema cuántico con complejos entrelazados: amplitudes $\mathrm{CBE}(W,F)$ como variables, compuertas como matrices de esos complejos y unitariedad $U^{*}U=I$ como cláusulas CNF (14 ejemplos, 14/14 en verde; el ejemplo de síntesis de compuertas construye una CNF de 9220 variables y 49210 cláusulas que enumera exactamente los cuatro modelos $\{cX:c\in\{1,i,-1,-i\}\}$). Las dos conjeturas del texto original —LOGOS probabilístico y $\mathrm{CLONP}=\mathrm{PSPACE}$— quedan demostradas: el documento no contiene ninguna afirmación etiquetada como conjetura.

<i>The document comes with its exact verification system (integer and rational arithmetic, no floating point except in two bounds involving $\exp$ and $\log$) and with **SATX**, the quantum subsystem with intertwined complexes: amplitudes $\mathrm{CBE}(W,F)$ as variables, gates as matrices of those complexes, and unitarity $U^{*}U=I$ as CNF clauses (14 examples, 14/14 passing; the gate-synthesis example builds a CNF of 9220 variables and 49210 clauses that enumerates exactly the four models $\{cX:c\in\{1,i,-1,-i\}\}$). The two conjectures of the original text — probabilistic LOGOS and $\mathrm{CLONP}=\mathrm{PSPACE}$ — are proved: the document contains no statement labelled as a conjecture.</i>

### Documento de síntesis / Synthesis document

**Un solo objeto, cinco lenguajes — Unidad matemática de la obra** (13 pp. la edición española, 12 pp. la inglesa; 12 de diciembre de 2026, mapa actualizado el 14 de diciembre con la arista 14). Integra el análisis del corpus con la investigación $\log_2$: mapa de relaciones, cápsulas de los seis clústeres, once leyes parciales y totales, resultados nuevos N1–N9, tabla de puentes, problemas abiertos P1–P18 y Q1–Q5 y líneas L1–L7. [PDF español](SINTESIS_UNIFICADA.pdf) · [English PDF](UNIFIED_SYNTHESIS.pdf).

<i>One Object, Five Languages — Mathematical Unity of the Work (13 pp. Spanish edition, 12 pp. English edition; December 12, 2026, map updated on December 14 with edge 14). It integrates the corpus analysis with the $\log_2$ investigation: map of relations, capsules for the six clusters, eleven partial and total laws, new results N1–N9, bridge table, open problems P1–P18 and Q1–Q5, and lines L1–L7. [Spanish PDF](SINTESIS_UNIFICADA.pdf) · [English PDF](UNIFIED_SYNTHESIS.pdf).</i>

---

## Estado y revisión / Status and review

| Bloque / Block | Estado / Status |
|---|---|
| Corpus certificado / Certified corpus | 15 documentos; 12 sin errores; ECN, POG y GET con hallazgos corregidos y re-verificados; Locality condicionado a correcciones editoriales / 15 documents; 12 without errors; ECN, POG and GET with corrected and re-verified findings; Locality conditioned on editorial corrections |
| Revisión estricta / Strict review | 2 documentos (ES/EN) / 2 documents (ES/EN) |
| Síntesis unificada (ES/EN) / Unified synthesis | Revisión interna adversarial en cinco rondas (R1: 5 hallazgos de consistencia; R2: cierre; R3: compilación y maqueta; R4: espejo inglés verificado; R5: integración de GET, arista 14 verificada contra la tabla); 240 comprobaciones (126 + 114) / Internal adversarial review in five rounds (R1: 5 consistency findings; R2: closure; R3: build and layout; R4: verified English mirror; R5: GET integration, edge 14 checked against the table); 240 checks (126 + 114) |
| HESS | Aceptado; discrepancias texto↔código resueltas el 12-12-2026; estudio rehecho con certificación independiente contra SLIME (624 instancias, $R=2048$): 296/296 SAT certificadas resueltas, 22 certificados nuevos, 256 UNSAT en UNKNOWN, 0 modelos inválidos, 0 discrepancias; los resultados no reproducibles de la versión anterior se retiraron (Observación 5.10); espejo inglés verificado; selftests 10/10 en C y 10/10 en Python / Accepted; text↔code discrepancies resolved on 2026-12-12; study redone with independent SLIME certification (624 instances, $R=2048$): 296/296 certified SAT solved, 22 new certificates, 256 UNSAT left UNKNOWN, 0 invalid models, 0 discrepancies; non-reproducible results of the previous version withdrawn; verified English mirror; selftests 10/10 in C and 10/10 in Python |
| Manuscritos y líneas / Manuscripts and lines | Sin revisión estricta; preprints publicados para discusión / No strict review; preprints released for discussion |
| Selección de niveles de norma / Norm-level selection | Preprint con revisión interna asistida por modelo (documentada en el propio PDF); hallazgos F1–F6 incorporados; sobre el preprint de K. Zhang ([kzoacn/math](https://github.com/kzoacn/math)) / Preprint with internal model-assisted review (documented in the PDF itself); findings F1–F6 incorporated; built on K. Zhang's preprint ([kzoacn/math](https://github.com/kzoacn/math)) |
| Computación clónica / Cloning computation | Revisión adversarial doble (corrección y refutación) y espejo ES/EN; las dos conjeturas cerradas como teoremas; verificación exacta en lispy y en Python (6364 + 6099 + 3512 + 5809 comprobaciones, 0 fallas) / Double adversarial review (correction and refutation) and ES/EN mirror; both conjectures closed as theorems; exact verification in lispy and Python |
| ECDLP | Preprint con revisión adversarial interna en 18 rondas (hallazgos corregidos; última ronda sin hallazgos); constante condicional a la hipótesis de soporte $H_R$, desmentida por los datos de $h=2$ / Preprint with internal adversarial review in 18 rounds (findings fixed; last round clean); constant conditional on the support hypothesis $H_R$, contradicted by the $h=2$ data |

La auditoría completa, con veredictos, inventarios de teoremas, hallazgos y correcciones, está en [`PEER_REVIEW.md`](PEER_REVIEW.md). Observaciones abiertas: [Issues](https://github.com/maxtuno/riveros_obras_completas/issues).

<i>The complete audit, with verdicts, theorem inventories, findings, and corrections, is in [`PEER_REVIEW.md`](PEER_REVIEW.md). Open observations: [Issues](https://github.com/maxtuno/riveros_obras_completas/issues).</i>

## Reproducibilidad / Reproducibility

Las herramientas incluyen `--selftest`. La síntesis registra **240 comprobaciones independientes** ejecutadas en el entorno del proyecto —126 del corpus y 114 de las leyes $\log_2$—, todas sin fallos: Ecuación SAT por barrido directo, Thue–Morse, $\chi_\sqcup$ por programación dinámica exacta, elevación prima con factorización independiente (sympy), linealización de HESS, ancho medio por cuadratura y Monte Carlo, y las leyes parciales y totales de $\log_2$ (dirección, conservación, simetría de divisores, separación y graduación). El estudio HESS vigente certifica **624 instancias de 3-SAT duro contra SLIME** —296 satisfacibles y 256 insatisfacibles certificadas más 72 timeouts de SLIME—: con $R=2048$ reinicios HESS resuelve las 296 satisfacibles certificadas y 22 de las que SLIME no resuelve en 60 s (318 modelos, todos verificados por un programa independiente del código C), deja las 256 insatisfacibles en UNKNOWN y no emite ningún modelo inválido; la correspondencia con SLIME es exacta sobre las 552 instancias certificadas. Cada cifra del artículo se recalcula desde los CSV con `hess/verify_paper.py` (y lo mismo sobre el espejo inglés). El documento GET añade su propia suite (tests T0–T9, `verificacion/geometria_epistemica_tensorial_selftest.py`): cuadratura del ancho medio de la paridad, Monte Carlo con semilla fija, rango por aplanamiento y calibración de celda unitaria; la revisión de pares repitió la cuadratura de forma independiente, y `verificacion/check_get_mirror.py` comprueba que las dos ediciones de GET tienen la misma estructura y las mismas cifras.

<i>The tools include `--selftest`. The synthesis records **240 independent checks** run in the project environment (126 for the corpus and 114 for the $\log_2$ laws), all without failures: SAT Equation by direct scan, Thue–Morse, $\chi_\sqcup$ by exact dynamic programming, prime lifting with independent factorization (sympy), HESS linearization, mean width by quadrature and Monte Carlo, and the partial and total $\log_2$ laws (direction, conservation, divisor symmetry, separation, and gradation). The current HESS study certifies **624 hard 3-SAT instances against SLIME** — 296 satisfiable and 256 unsatisfiable certified, plus 72 SLIME timeouts —: with $R=2048$ restarts HESS solves the 296 certified satisfiable instances and 22 that SLIME cannot solve in 60 s (318 models, all verified by a program independent of the C code), leaves the 256 unsatisfiable ones in UNKNOWN and emits no invalid model; the correspondence with SLIME is exact over the 552 certified instances. Every figure in the article is recomputed from the CSVs by `hess/verify_paper.py` (and likewise on the English mirror). The GET document adds its own suite (tests T0–T9, `verificacion/geometria_epistemica_tensorial_selftest.py`): quadrature of the parity mean width, fixed-seed Monte Carlo, flattening rank, and unit-cell calibration; the peer review repeated the quadrature independently, and `verificacion/check_get_mirror.py` checks that the two GET editions share structure and figures.</i>

## Licencia / License

Licencia en [`LICENSE.txt`](LICENSE.txt): obra y código propietarios, todos los derechos reservados.

<i>License in [`LICENSE.txt`](LICENSE.txt): proprietary work and code, all rights reserved.</i>

© 2025–2026 Oscar Riveros. Todos los derechos reservados. / All rights reserved.
