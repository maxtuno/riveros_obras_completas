# Obras Completas — Oscar Riveros
## Complete Works — Oscar Riveros

**Un objeto. Cinco lenguajes. Dos elevaciones. Un puente.**  
<i>One object. Five languages. Two liftings. One bridge.</i>

---

Este repositorio reúne la obra matemática de Oscar Riveros (2025–2026): dos programas —la geometría euclidiana del espectro asintótico de tensores y la compilación del conocimiento con su geometría epistémica—, catorce documentos certificados en `PEER_REVIEW.md`, dos documentos con revisión de pares estricta, siete manuscritos de trabajo (preprints, con anexo), un documento de líneas de investigación abiertas, tres libros, tres herramientas de referencia y dos ediciones (español e inglés) de una **síntesis unificada** que integra el corpus con la investigación sobre la relación $\log_2$ en la Ecuación SAT y la elevación prima.

La tesis que organiza la obra: la región prohibida $U(F)$ de una CNF es **un solo objeto** que admite **cinco lenguajes exactos** —máscara binaria, cubos disjuntos, divisor del primorial, coeficientes de Walsh y medida/volumen—, dos **elevaciones numéricas** —la binaria, tropical, y la prima, aditiva— y un **puente logarítmico** que convierte la dicotomía entre el máximo y la suma en leyes exactas: dirección, conservación de masa, simetría de divisores, disociación, separación y logaritmo graduado.

<i>This repository collects Oscar Riveros's mathematical work (2025–2026): two programs — the Euclidean geometry of the asymptotic spectrum of tensors and knowledge compilation with its epistemic geometry —, fourteen documents certified in `PEER_REVIEW.md`, two strictly peer-reviewed documents, seven working manuscripts (preprints, plus an appendix), one document of open research lines, three books, three reference tools, and a unified synthesis in Spanish and English integrating the corpus with the $\log_2$ investigation of the SAT Equation and the prime lifting.</i>

<i>The organizing thesis: the forbidden region $U(F)$ of a CNF is **one object** admitting **five exact languages** — binary mask, disjoint cubes, primorial divisor, Walsh coefficients, and measure/volume —, two **numerical liftings** — tropical binary and additive prime —, and a **logarithmic bridge** that turns the max-versus-sum dichotomy into exact laws: direction, mass conservation, divisor symmetry, dissociation, separation, and graded logarithm.</i>

![Mapa de la obra / Map of the work](assets/mapa-obra-en.svg)

<i>Figura 1. Mapa de la obra. Los números remiten a la tabla siguiente.</i>
<i>Figure 1. Map of the work. The numbers refer to the table below.</i>

### Las aristas del mapa / The edges of the map

| # | Arista / Edge | Contenido / Content | Estatuto / Status |
|---|---|---|---|
| 1–5 | $U(F)$ y sus lenguajes / and its languages | la misma región en máscara, cubos, primos, Walsh y medida / the same region in mask, cubes, primes, Walsh, and measure | identidad exacta / exact identity |
| 6 | Máscara–Cubos / Mask–Cubes | $\mathrm{popcnt}(S(F))=\lvert U(F)\rvert=\sum_u\mathrm{vol}(u)$ | teorema / theorem |
| 7 | Máscara–Prima / Mask–Prime | $L(A\cup B)=\mathrm{lcm}=\mathrm{rad}(L(A)L(B))$; OR ↔ radical / OR ↔ radical | teorema / theorem |
| 8 | Máscara–$\log_2$ / Mask–$\log_2$ | $\lfloor\log_2 S(F)\rfloor=\max_C u_C$; la cola fraccionaria codifica el resto / the fractional tail encodes the rest | teorema nuevo / new theorem |
| 9 | Prima–$\log_2$ / Prime–$\log_2$ | $\log_2 N^++\log_2 N^-=\log_2 P_n$; simetría de divisores; separación / divisor symmetry; separation | teorema nuevo / new theorem |
| 10 | Cubos–Tensores / Cubes–Tensors | $\chi_\sqcup$ no submodular frente a $\delta$ submodular; el cubo de Hamming no es CAT(0) / $\chi_\sqcup$ fails submodularity while $\delta$ satisfies it; the Hamming cube is not CAT(0) | frontera demostrada / proved frontier |
| 11 | Máscara–HESS / Mask–HESS | $\mathrm{score}=2^{K-1}\mathrm{sat}$ y umbral / and threshold $B=W-2^{K-1}m$ | teorema / theorem |
| 12 | Medida–Epistémica / Measure–Epistemic | $V_K(\Phi)$ como conteo continuo de modelos; $\kappa$ como distancia sintaxis–semántica / as continuous model count; $\kappa$ as the syntax–semantics distance | teorema / modelo / theorem / model |
| 13 | Cubos–Epistémica / Cubes–Epistemic | las barreras exponenciales $2^{n-1}$ y $2^n$ como curvatura positiva / the exponential barriers $2^{n-1}$ and $2^n$ as positive curvature | teorema / metaformal / theorem / metaformal |

---

## Marco: Xeno Math / Framework: Xeno Math

La **Xeno Math** es matemática formal no estándar (no académica) cuyos métodos de investigación usan las máximas capacidades humanas aumentadas con las capacidades de modelos de frontera. Trabaja con definiciones, teoremas y pruebas, y despliega una disciplina propia: **codificación exacta** de cada objeto (un número o una familia finita con identidades exactas), **exploración asistida** de conjeturas y pruebas con modelos de frontera, **etiqueta de estatuto** (demostrado, modelo, conjetura, metaformal) y **verificación reproducible** (barrido directo, factorización independiente, programación dinámica exacta, cuadratura, Monte Carlo, selftests). La obra de Riveros se desarrolla en este marco y aplica esa disciplina documento a documento.

<i>Xeno Math is non-standard (non-academic) formal mathematics whose research methods combine the highest human capabilities with the capabilities of frontier models. It works with definitions, theorems, and proofs, and deploys a discipline of its own: **exact encoding** of each object (a number or a finite family with exact identities), **assisted exploration** of conjectures and proofs with frontier models, **status labels** (proved, model, conjecture, metaformal), and **reproducible verification** (direct scan, independent factorization, exact dynamic programming, quadrature, Monte Carlo, selftests). Riveros's work develops within this frame and applies that discipline document by document.</i>

### Cómo leer la obra / How to read the work

1. **Entrada conceptual / Conceptual entry:** [La red logística de los tensores](La%20red%20log%C3%ADstica%20de%20los%20tensores.pdf) → [Geometría euclidiana en el espectro asintótico de tensores](Geometr%C3%ADa%20euclidiana%20en%20el%20espectro%20asint%C3%B3tico%20de%20tensores.pdf) → ensayo / essay [La estructura y sus cabezales](https://www.amazon.es/dp/B0HSG2XDBN).
2. **Entrada técnica / Technical entry:** el corpus certificado (tabla inferior) / the certified corpus (table below) → `PEER_REVIEW.md` para veredictos y hallazgos / for verdicts and findings.
3. **Entrada de investigación / Research entry:** [Síntesis unificada / Unified synthesis](SINTESIS_UNIFICADA.pdf) → [Líneas de investigación / Research lines](lineas_investigacion.pdf) → los preprints / the preprints.

---

## Resultados centrales / Central results

| Clúster / Cluster | Resultado insignia / Flagship result | Estatuto / Status |
|---|---|---|
| Tensores / Tensors | Ley del ancho medio $\delta(V)=W(V)$ y planos espectrales de toda dimensión sobre todo cuerpo; todo espacio espectral geodésico completo es CAT(0) / Mean-width law $\delta(V)=W(V)$ and spectral planes of every dimension over every field; every complete geodesic spectral space is CAT(0) | teoremas / theorems |
| Ecuación SAT y compilación / SAT Equation and compilation | $S(F)$ exacta (balanceada y generalizada); $\mathrm{popcnt}=\lvert U(F)\rvert=\sum\mathrm{vol}$; barreras de paridad $2^{n-1}$ y fragmentación $2^n$ / exact $S(F)$ (balanced and generalized); parity barrier $2^{n-1}$ and fragmentation $2^n$ | teoremas / theorems |
| Elevación prima / Prime lifting | $N_F^+N_F^-=P_n$; $\omega(N_F^-)=\log_2\tau(N_F^-)$ (conteo de modelos / model count); perfil, MaxSAT, sombra modular y obstáculo del radical / profile, MaxSAT, modular shadow, and radical obstruction | teoremas / theorems |
| $\log_2$ (nuevo / new) | Once leyes: dirección, forma cerrada, conservación de masa, exceso, partición, curvas, simetría de divisores, densidad del perfil, disociación, separación y logaritmo graduado / Eleven laws: direction, closed form, mass conservation, excess, partition, curves, divisor symmetry, profile density, dissociation, separation, and graded logarithm | teoremas nuevos, verificados / new theorems, verified |
| Algoritmos / Algorithms | HESS: linealización exacta de MAX-3SAT a MAX-LIN2, $\mathrm{score}=2^{K-1}\mathrm{sat}$, umbral $B$; 686/686 SAT certificadas / exact linearization of MAX-3SAT to MAX-LIN2; 686/686 certified SAT | teoremas + implementación / theorems + implementation |
| Geometría epistémica / Epistemic geometry | $\kappa$ como valor óptimo de una interfaz; barreras como curvatura positiva; ECN, POG, Locality, TCOC, Autorreferencia / $\kappa$ as the optimal value of an interface; barriers as positive curvature; ECN, POG, Locality, TCOC, Safe Self-Reference | teoremas / modelos / theorems / models |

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
| Corpus certificado / Certified corpus | 14 | Auditoría teorema por teorema en `PEER_REVIEW.md` (entradas 1–14) / Theorem-by-theorem audit in `PEER_REVIEW.md` (entries 1–14) | Certificado / Certified |
| Revisión estricta / Strict review | 2 | *El conocimiento finito es SAT / Finite Knowledge is SAT* (ES/EN) | Revisión de pares estricta / Strict peer review |
| Manuscritos / Manuscripts | 7 | Consultas comprimidas, complejidad de representaciones, simetría/rango, normalización certificada, reducción SAT→FACT, anexo y aritmética modular / Compressed queries, representation complexity, symmetry/rank, certified normalization, SAT→FACT reduction, appendix, and modular arithmetic | Preprints en curso / Working preprints |
| Líneas de investigación / Research lines | 1 | Zetas de fórmulas, radical modular, jerarquía $V_d$ / Zetas of formulas, modular radical, $V_d$ hierarchy | Propuestas abiertas / Open proposals |
| Libros / Books | 3 | Ensayo, clase magistral y volumen logístico / Essay, master class, and logistics volume | Síntesis y formación / Synthesis and teaching |
| Herramientas / Tools | 3 | `cnf_prima.py`, `generador_cnf.py`, `hess_sat.py` | Con `--selftest` / With `--selftest` |
| Material / Material | 2 | `Simetria_Rango_Compresion_material.zip`; `assets/` (mapa en SVG / map in SVG) | Reproducible / Reproducible |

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

### Corpus certificado / Certified corpus (14)

Cada documento fue auditado teorema por teorema, definición por definición, con verificación simbólica o numérica independiente y auditorías adversariales cuando hizo falta. Veredictos, hallazgos y correcciones: [`PEER_REVIEW.md`](PEER_REVIEW.md).

<i>Every document was audited theorem by theorem, definition by definition, with independent symbolic or numerical verification and adversarial audits where needed. Verdicts, findings, and corrections: [`PEER_REVIEW.md`](PEER_REVIEW.md).</i>

| Documento / Document | Contenido / Content | Estado / Status |
|---|---|---|
| [A Unique Encoding of Satisfying Assignments](A_Unique_Encoding_of_Satisfying_Assignments.pdf) | El teorema de la Ecuación SAT para CNF balanceadas / The SAT Equation theorem for balanced CNFs | Certificado / Certified |
| [Sat Equation — generalización / generalization](sat-equation-generalized.pdf) · [ES](SAT_Equation_ES.pdf) | Generalización a CNF arbitraria por OR bit a bit, sin acarreos / Generalization to arbitrary CNF via bitwise OR, carry-free | Certificado / Certified |
| [COVERTRACE-SAT (Vol. I)](COVERTRACE_SAT_Disjoint_Subcube_Unificado.pdf) · [ES](COVERTRACE_SAT_Disjoint_Subcube_Unificado_ES.pdf) | Compilación por subcubos disjuntos, cota de paridad, Fourier, certificado poliédrico / Disjoint-subcube compilation, parity bound, Fourier, polyhedral certificate | Certificado / Certified |
| [Conexiones SAT–COVERTRACE / Connections](Conexiones_SAT_Equation_COVERTRACE_ES.pdf) | $\mathrm{popcnt}=\lvert U(F)\rvert=\sum\mathrm{vol}$; dualidad acarreo–disyunción; Thue–Morse / carry–disjunction duality; Thue–Morse | Certificado / Certified |
| [HESS](HESS.pdf) · [EN](HESS_EN.pdf) | Linealización de Fourier, umbral exacto $B$, portfolio, sonoridad, 1000 instancias / Fourier linearization, exact threshold $B$, portfolio, soundness, 1000 instances | Certificado / Certified |
| [Epistemic Geometry](epistemic_geometry_riveros.pdf) | Marco unificador, verificación finita, curvatura, trilema 8.7 y obstrucción 8.8 / Unifying frame, finite verification, curvature, trilemma 8.7, obstruction 8.8 | Certificado / Certified |
| [Epistemic Geometry of Closure](Epistemic_Geometry_of_Closure%20-%20Riveros.pdf) | SCE-IM: curvatura, fases A/B/C, zipper y estabilidad con recursos / curvature, phases A/B/C, zipper, and resource stability | Certificado / Certified |
| [Continuous Epistemic Geometry](continuous_epistemic_geometry.pdf) | Semántica continua, Monte Carlo con Hoeffding, compilación disjunta y barrera $2^n$ / Continuous semantics, Monte Carlo with Hoeffding, disjoint compilation, $2^n$ barrier | Certificado / Certified |
| [Coherent Flow](coherent_flow_companion.pdf) | Islas coherentes, balance detallado, curvatura KL y equilibrio único / Coherent islands, detailed balance, KL curvature, unique equilibrium | Certificado / Certified |
| [Epistemic Closure Nets](Epistemic_Closure_Net%20-%20Riveros.pdf) | Red tipada, holonomía, cociclos, bancos finitos y nodo P1★ / Typed net, holonomy, cocycles, finite banks, node P1★ | Certificado / Certified |
| [Physical Observer Geometry](Physical_Observer_Geometry_LaTeX_v2.pdf) | Holonomía de protocolo, orden por no-clausura y obstrucciones espectrales / Protocol holonomy, order by non-closure, spectral obstructions | Certificado / Certified |
| [Locality, Soft Causal Cones](Locality_Soft_Causal_Cones_and_Informati.pdf) | Lieb–Robinson, Duhamel, supresión exponencial de agencia y cierre de capacidad / Lieb–Robinson, Duhamel, exponential suppression of agency, capacity closure | Certificado / Certified¹ |
| [TCOC](tcoc_riveros.pdf) | Conservación de óptimos, transferencia de complejidad y levantamientos exactos / Conservation of optima, complexity transfer, exact liftings | Certificado / Certified |
| [Autorreferencia Segura / Safe Self-Reference](Autorreferencia%20Segura%20-%20Riveros.pdf) | Velocidad crítica, divergencia, tubos invariantes y no-retorno / Critical velocity, divergence, invariant tubes, non-return | Certificado / Certified |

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

Material reproducible de simetría y rango / Reproducible material for symmetry and rank: [`Simetria_Rango_Compresion_material.zip`](Simetria_Rango_Compresion_material.zip) (scripts, instancias, salidas, revisión y hashes / scripts, instances, outputs, review, and hashes).

### Líneas de investigación / Research lines

**Aritmética de divisores, radical modular y variedades $V_d$ sobre $\mathbb F_2$** — Tres líneas abiertas que nacen de la elevación prima: zetas de fórmulas, radical y colisiones modulares, y jerarquía de variedades con presentación de grado acotado. [ES](lineas_investigacion.pdf) · [EN](Research_Lines.pdf). Naturaleza: propuestas abiertas al público, sin revisión estricta. / <i>Three open lines arising from the prime lifting: zetas of formulas, radical and modular collisions, and the hierarchy of varieties with bounded-degree presentation. Nature: open proposals to the public, without strict review.</i>

### Herramientas / Tools

- **`cnf_prima.py`** — Elevación prima de una CNF DIMACS: $N_F^+$, $N_F^-$, $M_F$, $P_n$; perfil, conteo de modelos, $\tau$, $\mu$, MinUNSAT y MaxSAT; verificación por evaluación y salida JSON. / <i>Prime lifting of a DIMACS CNF: $N_F^+$, $N_F^-$, $M_F$, $P_n$; profile, model count, $\tau$, $\mu$, MinUNSAT, and MaxSAT; evaluation check and JSON output.</i>
- **`generador_cnf.py`** — Generador reproducible de instancias CNF: anchos, modelo plantado, cláusulas únicas, tautologías y cláusula vacía. / <i>Reproducible CNF instance generator: widths, planted model, unique clauses, tautologies, and empty clause.</i>
- **`hess_sat.py`** — Solver experimental de 3-SAT sobre la linealización exacta MAX-LIN2: umbral $B$, portfolio, pulido y reparación, modelo verificado contra la CNF original. / <i>Experimental 3-SAT solver over the exact MAX-LIN2 linearization: threshold $B$, portfolio, polishing and repair, model verified against the original CNF.</i>

```bash
python cnf_prima.py instancia.cnf --verify
python generador_cnf.py --n 8 --m 20 --width 3 --planted-model --seed 7 --output instancia.cnf --stats
python hess_sat.py instancia.cnf --all --stats
python cnf_prima.py --selftest && python generador_cnf.py --selftest && python hess_sat.py --selftest
```

Selftests actuales / Current selftests: 11/11 (prima / prime), 8/8 (generador / generator), 3/3 (HESS). La implementación de referencia (`hess_sat.py`) acompaña al corpus; la corrección texto↔código del 12-12-2026 está registrada en `PEER_REVIEW.md`. / <i>The reference implementation (`hess_sat.py`) accompanies the corpus; the text↔code correction of 2026-12-12 is recorded in `PEER_REVIEW.md`.</i>

### Documento de síntesis / Synthesis document

**Un solo objeto, cinco lenguajes — Unidad matemática de la obra** (12 pp. por edición, 12 de diciembre de 2026; español e inglés). Integra el análisis del corpus con la investigación $\log_2$: mapa de relaciones, cápsulas de los seis clústeres, once leyes parciales y totales, resultados nuevos N1–N9, tabla de puentes, problemas abiertos P1–P18 y Q1–Q5 y líneas L1–L7. [PDF español](SINTESIS_UNIFICADA.pdf) · [English PDF](UNIFIED_SYNTHESIS.pdf).

<i>One Object, Five Languages — Mathematical Unity of the Work (12 pp. per edition, December 12, 2026; Spanish and English). It integrates the corpus analysis with the $\log_2$ investigation: map of relations, capsules for the six clusters, eleven partial and total laws, new results N1–N9, bridge table, open problems P1–P18 and Q1–Q5, and lines L1–L7. [Spanish PDF](SINTESIS_UNIFICADA.pdf) · [English PDF](UNIFIED_SYNTHESIS.pdf).</i>

---

## Estado y revisión / Status and review

| Bloque / Block | Estado / Status |
|---|---|
| Corpus certificado / Certified corpus | 14 documentos; 12 sin errores; ECN y POG con errores corregidos y re-verificados; Locality condicionado a correcciones editoriales / 14 documents; 12 without errors; ECN and POG with corrected and re-verified errors; Locality conditioned on editorial corrections |
| Revisión estricta / Strict review | 2 documentos (ES/EN) / 2 documents (ES/EN) |
| Síntesis unificada (ES/EN) / Unified synthesis | Revisión interna adversarial en cuatro rondas (R1: 5 hallazgos de consistencia; R2: cierre; R3: compilación y maqueta; R4: espejo inglés verificado); 240 comprobaciones (126 + 114) / Internal adversarial review in four rounds (R1: 5 consistency findings; R2: closure; R3: build and layout; R4: verified English mirror); 240 checks (126 + 114) |
| HESS | Aceptado; discrepancias texto↔código resueltas el 12-12-2026; PDFs regenerados; selftest 3/3 / Accepted; text↔code discrepancies resolved on 2026-12-12; PDFs regenerated; selftest 3/3 |
| Manuscritos y líneas / Manuscripts and lines | Sin revisión estricta; preprints publicados para discusión / No strict review; preprints released for discussion |

La auditoría completa, con veredictos, inventarios de teoremas, hallazgos y correcciones, está en [`PEER_REVIEW.md`](PEER_REVIEW.md). Observaciones abiertas: [Issues](https://github.com/maxtuno/riveros_obras_completas/issues).

<i>The complete audit, with verdicts, theorem inventories, findings, and corrections, is in [`PEER_REVIEW.md`](PEER_REVIEW.md). Open observations: [Issues](https://github.com/maxtuno/riveros_obras_completas/issues).</i>

## Reproducibilidad / Reproducibility

Las herramientas incluyen `--selftest`. La síntesis registra **240 comprobaciones independientes** ejecutadas en el entorno del proyecto —126 del corpus y 114 de las leyes $\log_2$—, todas sin fallos: Ecuación SAT por barrido directo, Thue–Morse, $\chi_\sqcup$ por programación dinámica exacta, elevación prima con factorización independiente (sympy), linealización de HESS, ancho medio por cuadratura y Monte Carlo, y las leyes parciales y totales de $\log_2$ (dirección, conservación, simetría de divisores, separación y graduación). El estudio HESS con 1000 instancias resuelve 686/686 SAT certificadas con 0 falsos positivos.

<i>The tools include `--selftest`. The synthesis records **240 independent checks** run in the project environment (126 for the corpus and 114 for the $\log_2$ laws), all without failures: SAT Equation by direct scan, Thue–Morse, $\chi_\sqcup$ by exact dynamic programming, prime lifting with independent factorization (sympy), HESS linearization, mean width by quadrature and Monte Carlo, and the partial and total $\log_2$ laws (direction, conservation, divisor symmetry, separation, and gradation). The 1000-instance HESS study solves 686/686 certified SAT with 0 false positives.</i>

## Aviso y licencia / Disclaimer and license

El aviso del autor sobre el alcance de la obra, la asistencia de IA y el estatus falseable de la matemática está en [`DISCLAMER.md`](DISCLAMER.md). Licencia en [`LICENSE.txt`](LICENSE.txt).

<i>The author's disclaimer on the scope of the work, AI assistance, and the falsifiable status of mathematics is in [`DISCLAMER.md`](DISCLAMER.md). License in [`LICENSE.txt`](LICENSE.txt).</i>

© 2025–2026 Oscar Riveros. Todos los derechos reservados. / All rights reserved.
