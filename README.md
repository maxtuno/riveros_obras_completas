# Obras Completas — Oscar Riveros
## Complete Works — Oscar Riveros

**Un objeto. Cinco lenguajes. Dos elevaciones. Un puente.**  
*One object. Five languages. Two liftings. One bridge.*

---

Este repositorio reúne la obra matemática de Oscar Riveros (2025–2026): dos programas —la geometría euclidiana del espectro asintótico de tensores y la compilación del conocimiento con su geometría epistémica—, catorce documentos certificados en `PEER_REVIEW.md`, dos documentos con revisión de pares estricta, siete manuscritos de trabajo (con anexo), un documento de líneas de investigación abiertas, tres libros, tres herramientas de referencia y dos ediciones (español e inglés) de una **síntesis unificada** que integra el corpus con la investigación sobre la relación $\log_2$ en la Ecuación SAT y la elevación prima.

La tesis que organiza la obra: la región prohibida $U(F)$ de una CNF es **un solo objeto** que admite **cinco lenguajes exactos** —máscara binaria, cubos disjuntos, divisor del primorial, coeficientes de Walsh y medida/volumen—, dos **elevaciones numéricas** —la binaria, tropical, y la prima, aditiva— y un **puente logarítmico** que convierte la dicotomía entre el máximo y la suma en leyes exactas: dirección, conservación de masa, simetría de divisores, disociación, separación y logaritmo graduado.

*This repository collects Oscar Riveros's mathematical work (2025–2026): two programs — the Euclidean geometry of the asymptotic spectrum of tensors and knowledge compilation with its epistemic geometry —, fourteen documents certified in `PEER_REVIEW.md`, two strictly peer-reviewed documents, seven working manuscripts (plus an appendix), one document of open research lines, three books, three reference tools, and a unified synthesis in Spanish and English integrating the corpus with the $\log_2$ investigation of the SAT Equation and the prime lifting. The organizing thesis: the forbidden region $U(F)$ is one object with five exact languages, two numerical liftings (tropical binary; additive prime), and a logarithmic bridge that turns the max-vs-sum dichotomy into exact laws.*

![Mapa de la obra (TikZ, versión en inglés)](assets/mapa-obra-en.svg)

*Figura 1. Mapa de la obra (TikZ, versión en inglés). Los números remiten a la tabla siguiente.*

### Las aristas del mapa / The edges of the map

| # | Arista | Contenido | Estatuto |
|---|--------|-----------|----------|
| 1–5 | $U(F)$ y sus lenguajes | la misma región en máscara, cubos, primos, Walsh y medida | identidad exacta |
| 6 | Máscara–Cubos | $\mathrm{popcnt}(S(F))=\lvert U(F)\rvert=\sum_u\mathrm{vol}(u)$ | teorema |
| 7 | Máscara–Prima | $L(A\cup B)=\mathrm{lcm}=\mathrm{rad}(L(A)L(B))$; OR ↔ radical | teorema |
| 8 | Máscara–$\log_2$ | $\lfloor\log_2 S(F)\rfloor=\max_C u_C$; la cola fraccionaria codifica el resto | teorema nuevo |
| 9 | Prima–$\log_2$ | $\log_2 N^++\log_2 N^-=\log_2 P_n$; simetría de divisores; separación | teorema nuevo |
| 10 | Cubos–Tensores | $\chi_\sqcup$ no submodular frente a $\delta$ submodular; el cubo de Hamming no es CAT(0) | frontera demostrada |
| 11 | Máscara–HESS | $\mathrm{score}=2^{K-1}\mathrm{sat}$ y umbral $B=W-2^{K-1}m$ | teorema |
| 12 | Medida–Epistémica | $V_K(\Phi)$ como #SAT continuo; $\kappa$ como distancia sintaxis–semántica | teorema / modelo |
| 13 | Cubos–Epistémica | las barreras exponenciales ($2^{n-1}$, $2^n$) como curvatura positiva | teorema / metaformal |

---

## Marco: Xeno Math / Framework: Xeno Math

La **Xeno Math** es matemática formal no estándar (no académica) cuyos métodos de investigación usan las máximas capacidades humanas aumentadas con las capacidades de modelos de frontera. Trabaja con definiciones, teoremas y pruebas, y despliega una disciplina propia: **codificación exacta** de cada objeto (un número o una familia finita con identidades exactas), **exploración asistida** de conjeturas y pruebas con modelos de frontera, **etiqueta de estatuto** (demostrado, modelo, conjetura, metaformal) y **verificación reproducible** (barrido directo, factorización independiente, programación dinámica exacta, cuadratura, Monte Carlo, selftests). La obra de Riveros se desarrolla en este marco y aplica esa disciplina documento a documento.

*Xeno Math is non-standard (non-academic) formal mathematics whose research methods combine the highest human capabilities with the capabilities of frontier models. It works with definitions, theorems, and proofs, and deploys a discipline of its own: **exact encoding** of each object (a number or a finite family with exact identities), **assisted exploration** of conjectures and proofs with frontier models, **status labels** (proved, model, conjecture, metaformal), and **reproducible verification** (direct scan, independent factorization, exact dynamic programming, quadrature, Monte Carlo, selftests). Riveros's work develops within this frame and applies that discipline document by document.*

### Cómo leer la obra / How to read the work

1. **Entrada conceptual:** [La red logística de los tensores](La%20red%20log%C3%ADstica%20de%20los%20tensores.pdf) → [Geometría euclidiana en el espectro asintótico de tensores](Geometr%C3%ADa%20euclidiana%20en%20el%20espectro%20asint%C3%B3tico%20de%20tensores.pdf) → ensayo [La estructura y sus cabezales](https://www.amazon.es/dp/B0HSG2XDBN).
2. **Entrada técnica:** el corpus certificado (tabla inferior) → `PEER_REVIEW.md` para veredictos y hallazgos.
3. **Entrada de investigación:** [Síntesis unificada](SINTESIS_UNIFICADA.pdf) → [Líneas de investigación](lineas_investigacion.pdf) → los manuscritos.

---

## Resultados centrales / Central results

| Clúster | Resultado insignia | Estatuto |
|---|---|---|
| Tensores | Ley del ancho medio ($\delta(V)=W(V)$) y planos espectrales de toda dimensión sobre todo cuerpo; todo espacio espectral geodésico completo es CAT(0) | teoremas |
| Ecuación SAT y compilación | $S(F)$ exacta (balanceada y generalizada); $\mathrm{popcnt}=\lvert U(F)\rvert=\sum\mathrm{vol}$; barreras de paridad $2^{n-1}$ y fragmentación $2^n$ | teoremas |
| Elevación prima | $N_F^+N_F^-=P_n$; $\#\mathrm{SAT}=\omega(N_F^-)=\log_2\tau(N_F^-)$; perfil, MaxSAT, sombra modular y obstáculo del radical | teoremas |
| $\log_2$ (nuevo) | Once leyes: dirección, forma cerrada, conservación de masa, exceso, partición, curvas, simetría de divisores, densidad del perfil, disociación, separación y logaritmo graduado | teoremas nuevos, verificados |
| Algoritmos | HESS: linealización exacta de MAX-3SAT a MAX-LIN2, $\mathrm{score}=2^{K-1}\mathrm{sat}$, umbral $B$; 686/686 SAT certificadas | teoremas + implementación |
| Geometría epistémica | $\kappa$ como valor óptimo de una interfaz; barreras como curvatura positiva; ECN, POG, Locality, TCOC, Autorreferencia | teoremas / modelos |

## Un objeto, cinco lenguajes / One object, five languages

| Lenguaje | Objeto | Operación natural | Invariante de conteo |
|---|---|---|---|
| Denso | $S(F)\in[0,2^{2^n})$ | OR bit a bit | $\mathrm{popcnt}(S)=\lvert U(F)\rvert$ |
| Disperso | familia disjunta de subcubos | `CubeDiff` / `AddCube` | $\sum_u\mathrm{vol}(u)=\lvert U(F)\rvert$ |
| Aritmético | $N_F^+=L(U(F))$ divisor de $P_n$; $M_F$ | producto y radical | $\omega(N_F^-)=\log_2\tau(N_F^-)=\#\mathrm{SAT}$ |
| Espectral | coeficientes de Walsh $\hat f(\alpha)$ | transformada de Walsh–Hadamard | cota $\chi_\sqcup\ge2^d\max_{\lvert\alpha\rvert=d}\lvert\hat f\rvert$ |
| Geométrico | $U(\Phi)$, volumen de ventana $V_K(\Phi)$; curvatura $\kappa$ | compilación por cajas / flujo | $V_K(\Phi)=\mu(\mathrm{Mod}(\Phi)\cap K)$ |

---

## Arquitectura del repositorio / Repository architecture

| Capa | N | Contenido | Estado |
|---|---|---|---|
| Síntesis | 2 | *La ecuación, el primo y el ancho*: mapa TikZ, resultados, leyes $\log_2$, problemas y líneas (español e inglés) | Revisión interna (entrada 15) |
| Corpus certificado | 14 | Auditoría teorema por teorema en `PEER_REVIEW.md` (entradas 1–14) | Certificado |
| Revisión estricta | 2 | *El conocimiento finito es SAT* (ES/EN) | Revisión de pares estricta |
| Manuscritos | 7 | Consultas comprimidas, complejidad de representaciones, simetría/rango, normalización certificada, reducción SAT→FACT, anexo y aritmética modular | En curso, para discusión |
| Líneas de investigación | 1 | Zetas de fórmulas, radical modular, jerarquía $V_d$ | Propuestas abiertas |
| Libros | 3 | Ensayo, clase magistral y volumen logístico | Síntesis y formación |
| Herramientas | 3 | `cnf_prima.py`, `generador_cnf.py`, `hess_sat.py` | Con `--selftest` |
| Material | 2 | `Simetria_Rango_Compresion_material.zip`; `assets/` (mapa en SVG) | Reproducible |

---

## Biblioteca / Library

### Libros / Books

**La estructura y sus cabezales** — *The Structure and Its Heads*. Ensayo sobre los límites del conocimiento: el cabezal semántico, el plasma de semántica inconsistente, la clausura epistémica y la geometría del coste. Edición revisada, 2026.

<p align="center">
  <a href="https://www.amazon.es/dp/B0HSG2XDBN"><img src="images/la_estructura_y_sus_cabezales_cover.jpg" alt="La estructura y sus cabezales — portada" width="260"></a>
</p>

Disponible en Amazon: [EPUB](https://www.amazon.es/dp/B0HSFRG8BQ) · [Tapa blanda](https://www.amazon.es/dp/B0HSG2XDBN).

**Geometría euclidiana en el espectro asintótico de tensores** — Clase magistral I: La ley del ancho medio. Reconstrucción autocontenida, con ejercicios resueltos, del manuscrito de OpenAI homónimo: precios espectrales, ancho medio, espacios CAT(0), existencia de planos y aplicaciones. [PDF](Geometr%C3%ADa%20euclidiana%20en%20el%20espectro%20asint%C3%B3tico%20de%20tensores.pdf).

**La red logística de los tensores** — Volumen conceptual de la clase magistral: una analogía logística sostenida (envíos, rutas, palés, aduanas, auditorías) en nueve lecciones, con diccionario, ejemplos y límites de la analogía. [PDF](La%20red%20log%C3%ADstica%20de%20los%20tensores.pdf).

### Corpus certificado / Certified corpus (14)

Cada documento fue auditado teorema por teorema, definición por definición, con verificación simbólica o numérica independiente y auditorías adversariales cuando hizo falta. Veredictos, hallazgos y correcciones: [`PEER_REVIEW.md`](PEER_REVIEW.md).

| Documento | Contenido | Estado |
|---|---|---|
| [A Unique Encoding of Satisfying Assignments](A_Unique_Encoding_of_Satisfying_Assignments.pdf) | El teorema de la Ecuación SAT para CNF balanceadas | Certificado |
| [Sat Equation — generalización](sat-equation-generalized.pdf) · [ES](SAT_Equation_ES.pdf) | Generalización a CNF arbitraria por OR bit a bit, sin acarreos | Certificado |
| [COVERTRACE-SAT (Vol. I)](COVERTRACE_SAT_Disjoint_Subcube_Unificado.pdf) · [ES](COVERTRACE_SAT_Disjoint_Subcube_Unificado_ES.pdf) | Compilación por subcubos disjuntos, cota de paridad, Fourier, certificado poliédrico | Certificado |
| [Conexiones SAT–COVERTRACE](Conexiones_SAT_Equation_COVERTRACE_ES.pdf) | $\mathrm{popcnt}=\lvert U(F)\rvert=\sum\mathrm{vol}$; dualidad acarreo–disyunción; Thue–Morse | Certificado |
| [HESS](HESS.pdf) · [EN](HESS_EN.pdf) | Linealización de Fourier, umbral exacto $B$, portfolio, sonoridad, 1000 instancias | Certificado |
| [Epistemic Geometry](epistemic_geometry_riveros.pdf) | Marco unificador, verificación finita, curvatura, trilema 8.7 y obstrucción 8.8 | Certificado |
| [Epistemic Geometry of Closure](Epistemic_Geometry_of_Closure%20-%20Riveros.pdf) | SCE-IM: curvatura, fases A/B/C, zipper y estabilidad con recursos | Certificado |
| [Continuous Epistemic Geometry](continuous_epistemic_geometry.pdf) | Semántica continua, Monte Carlo con Hoeffding, compilación disjunta y barrera $2^n$ | Certificado |
| [Coherent Flow](coherent_flow_companion.pdf) | Islas coherentes, balance detallado, curvatura KL y equilibrio único | Certificado |
| [Epistemic Closure Nets](Epistemic_Closure_Net%20-%20Riveros.pdf) | Red tipada, holonomía, cociclos, bancos finitos y nodo P1★ | Certificado |
| [Physical Observer Geometry](Physical_Observer_Geometry_LaTeX_v2.pdf) | Holonomía de protocolo, orden por no-clausura y obstrucciones espectrales | Certificado |
| [Locality, Soft Causal Cones](Locality_Soft_Causal_Cones_and_Informati.pdf) | Lieb–Robinson, Duhamel, supresión exponencial de agencia y cierre de capacidad | Certificado¹ |
| [TCOC](tcoc_riveros.pdf) | Conservación de óptimos, transferencia de complejidad y levantamientos exactos | Certificado |
| [Autorreferencia Segura](Autorreferencia%20Segura%20-%20Riveros.pdf) | Velocidad crítica, divergencia, tubos invariantes y no-retorno | Certificado |

¹ Certificación matemática condicionada a correcciones editoriales de integridad y atribución registradas en `PEER_REVIEW.md`.

### Revisión estricta / Strict review

**El conocimiento finito es SAT** — *Finite Knowledge is SAT*: planificación, certificados, traza del verificador, caracterización de RE y horizonte de uniformidad. [ES](Conocimiento_Finito_es_SAT.pdf) · [EN](Finite_Knowledge_is_SAT.pdf).

### Manuscritos en curso / Work in progress

| Manuscrito | Contenido | Estado |
|---|---|---|
| [Reducción exacta de SAT a la factorización](reduccion_sat_factorizacion.pdf) · [EN](Exact_Reduction_SAT_to_Integer_Factorization.pdf) | Elevación prima, divisores complementarios del primorial, perfil de violaciones, MaxSAT y frontera de Levin | En curso |
| [Anexo: función booleana completa](anexo_codificacion_booleana_factorizacion.pdf) · [EN](Boolean_Function_Factorization_Appendix.pdf) | Tabla y $\#\mathrm{SAT}$ directos de $S_F$; perfil y MaxSAT bajo $\mathrm{FACT}\in\mathrm{FP}$; obstáculo de tamaño | En curso |
| [Aritmética modular y sombras](aritmetica_modular_funcion_booleana.pdf) · [EN](Modular_Arithmetic_Boolean_Function_Shadows.pdf) | Identidades con $\omega$, $\tau$ y $\mu$; sombra modular polinómica; obstáculo del radical | En curso |
| [Normalización certificada](Normalizacion_Certificada_P_vs_NP.pdf) · [EN](Certified_Normalization_P_vs_NP.pdf) | Transiciones con certificados, límite de paridad para CNF planas y normalizador híbrido | En curso |
| [Simetría, rango y compresión](Simetria_Rango_Compresion_Soluciones.pdf) · [EN](Symmetry_Rank_Solution_Compression.pdf) | Cociente por simetrías, HAMPATH como intersección órbita–subcubo, rango del tensor y cografos | En curso |
| [Consultas comprimidas](Consultas_Comprimidas_Ecuacion_SAT.pdf) · [EN](Compressed_Queries_on_the_SAT_Equation.pdf) | Bit, rank, select y oráculos de conteo; mapa de barreras de compilación | En curso |
| [Complejidad de representaciones](Complejidad_Representaciones_Ecuacion_SAT.pdf) · [EN](Representation_Complexity_SAT_Equation.pdf) | DSOP, ADSOP, ZDD y Fourier; composición por regiones; cotas por puertas traseras y treewidth | En curso |

Material reproducible de simetría y rango: [`Simetria_Rango_Compresion_material.zip`](Simetria_Rango_Compresion_material.zip) (scripts, instancias, salidas, revisión y hashes).

### Líneas de investigación / Research lines

**Aritmética de divisores, radical modular y variedades $V_d$ sobre $\mathbb F_2$** — Tres líneas abiertas que nacen de la elevación prima: zetas de fórmulas, radical y colisiones modulares, y jerarquía de variedades con presentación de grado acotado. [ES](lineas_investigacion.pdf) · [EN](Research_Lines.pdf). Naturaleza: propuestas abiertas al público, sin revisión estricta.

### Herramientas / Tools

- **`cnf_prima.py`** — elevación prima de una CNF DIMACS: $N_F^+$, $N_F^-$, $M_F$, $P_n$; perfil, `#SAT`, $\tau$, $\mu$, MinUNSAT y MaxSAT; verificación por evaluación y salida JSON.
- **`generador_cnf.py`** — generador reproducible de instancias CNF: anchos, modelo plantado, cláusulas únicas, tautologías y cláusula vacía.
- **`hess_sat.py`** — solver experimental de 3-SAT sobre la linealización exacta MAX-LIN2: umbral $B$, portfolio, pulido y reparación, modelo verificado contra la CNF original.

```bash
python cnf_prima.py instancia.cnf --verify
python generador_cnf.py --n 8 --m 20 --width 3 --planted-model --seed 7 --output instancia.cnf --stats
python hess_sat.py instancia.cnf --all --stats
python cnf_prima.py --selftest && python generador_cnf.py --selftest && python hess_sat.py --selftest
```

Selftests actuales: 11/11 (prima), 8/8 (generador), 3/3 (HESS). La implementación de referencia (`hess_sat.py`) acompaña al corpus; la corrección texto↔código del 12-12-2026 está registrada en `PEER_REVIEW.md`.

### Documento de síntesis / Synthesis document

**La ecuación, el primo y el ancho — Unidad matemática de la obra** (12 pp. por edición, 12 de diciembre de 2026; español e inglés). Integra el análisis del corpus con la investigación $\log_2$: mapa de relaciones en TikZ, cápsulas de los seis clústeres, once leyes parciales y totales, resultados nuevos N1–N9, tabla de puentes, problemas abiertos P1–P18 y Q1–Q5 y líneas L1–L7. [PDF español](SINTESIS_UNIFICADA.pdf) · [English PDF](UNIFIED_SYNTHESIS.pdf).

---

## Estado y revisión / Status and review

| Bloque | Estado |
|---|---|
| Corpus certificado | 14 documentos; 12 sin errores; ECN y POG con errores corregidos y re-verificados; Locality condicionado a correcciones editoriales |
| Revisión estricta | 2 documentos (ES/EN) |
| Síntesis unificada (ES/EN) | Revisión interna adversarial en cuatro rondas (R1: 5 hallazgos de consistencia; R2: cierre; R3: compilación y maqueta; R4: espejo inglés verificado); 240 comprobaciones (126 + 114) |
| HESS | Aceptado; discrepancias texto↔código resueltas el 12-12-2026; PDFs regenerados; selftest 3/3 |
| Manuscritos y líneas | Sin revisión estricta; publicados para discusión |

La auditoría completa, con veredictos, inventarios de teoremas, hallazgos y correcciones, está en [`PEER_REVIEW.md`](PEER_REVIEW.md). Observaciones abiertas: [Issues](https://github.com/maxtuno/riveros_obras_completas/issues).

## Reproducibilidad / Reproducibility

Las herramientas incluyen `--selftest`. La síntesis registra **240 comprobaciones independientes** ejecutadas en el entorno del proyecto (126 del corpus y 114 de las leyes $\log_2$), todas sin fallos: Ecuación SAT por barrido directo, Thue–Morse, $\chi_\sqcup$ por programación dinámica exacta, elevación prima con factorización independiente (sympy), linealización de HESS, ancho medio por cuadratura y Monte Carlo, y las leyes parciales y totales de $\log_2$ (dirección, conservación, simetría de divisores, separación y graduación). El estudio HESS con 1000 instancias resuelve 686/686 SAT certificadas con 0 falsos positivos.

## Aviso y licencia / Disclaimer and license

El aviso del autor sobre el alcance de la obra, la asistencia de IA y el estatus falseable de la matemática está en [`DISCLAMER.md`](DISCLAMER.md). Licencia en [`LICENSE.txt`](LICENSE.txt).

© 2025–2026 Oscar Riveros. Todos los derechos reservados. / All rights reserved.
