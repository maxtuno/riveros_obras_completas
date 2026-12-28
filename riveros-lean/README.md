# Riveros — formalización en Lean 4 de las Obras de Oscar Riveros

Paquete Lake con las definiciones, teoremas y pruebas de la obra de Oscar Riveros,
verificados por el núcleo de Lean 4. Sin `sorry`, sin axiomas añadidos: todo lo que
afirma un teorema de aquí está probado. Sólo depende del núcleo (`Init`): **no requiere
Mathlib**.

## Estructura

```
riveros-lean/
├── lakefile.toml            paquete `riveros`, lib `Riveros` (roots = ["Riveros"])
├── lean-toolchain           leanprover/lean4:v4.37.1
├── Riveros.lean             raíz: importa los 33 módulos (`import Riveros`)
├── Riveros/                 33 módulos (17,7k líneas, 977 teoremas)
└── verify/
    ├── check_axioms.lean    872 `#print axioms`, 0 `sorryAx`
    ├── verify_cubediff.lean barrido exhaustivo de CubeDiff (n ≤ 4)
    └── eval_cubediff.lean   evaluación de CubeDiff en casos concretos
```

Estado, fuentes y dependencias de cada ítem: la sección *Plan de formalización*, al final de este mismo README.

## Usarla desde otro proyecto Lean

Como con Mathlib: se añade el paquete como dependencia y se importa la raíz.

```toml
# lakefile.toml del consumidor
[[require]]
name = "riveros"
path = "../riveros-lean"
```

```lean
import Riveros          -- trae los 33 módulos
```

Por ejemplo, `Riveros.SAT.mask_testBit`, `Riveros.Cx.rowOK_iff`,
`Riveros.Cx.tseitin_sat_iff` y `Riveros.Cx.dispatch_row` quedan disponibles y se pueden
usar para probar cosas nuevas. (Comprobado con un proyecto de humo aparte.)

## Verificarla

```powershell
cd riveros-lean
lake build                                  # 33 módulos + raíz → 71 jobs
lake env lean verify\check_axioms.lean      # axiomas de 872 declaraciones
lake env lean verify\verify_cubediff.lean   # barrido de CubeDiff
```

Si `lake` no aparece en la sesión:
`$env:Path = "$env:USERPROFILE\.elan\bin;$env:Path"`.
Los módulos compilan también con `lean` a secas (sin Lake): `lean Riveros\SATEquation.lean` sale 0.

## Qué contiene

| grupo | módulos | contenido |
|---|---|---|
| Ecuación SAT | `SATEquation`, `ClauseMask`, `Parity`, `MaskAlgebra`, `CubeVolume`, `Cubes` | `mask`, `mask_testBit` (unicidad de la máscara), `#SAT = 2^n − popcnt S(F)`, forma cerrada de la máscara de cláusula, Thue–Morse, cota inferior DSOP de la paridad |
| Subcubos y DSOP | `CubeDiff`, `AddCube`, `Witness`, `Dsop`, `CubeInter`, `Contain`, `Query`, `Dfcnf` | `CubeDiff` (diferencia disjunta de cubos), `AddCube` (Teo. 4.1), testigo voraz y coste (Prop. 4.2), COVERTRACE es DSOP exacta (Teo. 7.3), consultas, dualidad DSOP ↔ DF-CNF (Teo. 4.3) |
| Fourier | `Walsh`, `Hess`, `FourierSparsity`, `Affine`, `AffineGen` | transformada de Walsh–Hadamard y Parseval, identidad de Fourier de una cláusula, espectro exacto de un cubo, Teo. 3.4 para sistemas lineales arbitrarios |
| Complejidad | `Complexity`, `Encoding`, `SatVerifier`, `ComplexityClosure` | modelo de máquina (`St`, `Op`, `Prog`, `run`, `cost`), clases `P`/`NP`/`coNP` y reducciones, codificación `CNF ↔ Word`, **`SAT ∈ NP`** (`verLang_inNP`), clausuras y colapso |
| Computación clónica | `Clonic` | masas enteras exactas (`totW`, `massW`, probabilidad ≤ 1, evento y complementario), selector binario (`selector_count`), ronda darwiniana (`darwin_total`, `darwin_success_mul`), mayoría de 3 (`maj3_count`), iteración exacta `d^(2^t)` (`failIter_eq`, `succIter_add`), ley uniforme ↔ `satCount` (`totW_one`, `massW_one`); pushforward por fibras (`sum_fiberList`, `sum_pushW`), selección condicionada (`totW_condW`), emparejamiento de hermanos (`countP_sib_row`, `countP_sib_total`, `countP_pos_tail`, `countP_sib_tail`); ronda darwiniana exacta (`darwinW`, `massW_darwinW`, `massW_darwinW_G`, `massW_darwinW_cond`, `massW_darwinW_fail`, `totW_darwinW`) e iterada (`darwinIter`, `totW_darwinIter`, `massW_darwinIter_fail` = `(T−a)^(2^t)`, `massW_darwinIter_G`, `massW_darwinIter_cond`); contracción exacta (`evalStep`, `sib_bit_eq`, `countP_sib_phi`, `countP_sib_phi_tail`) y LOGOS exacto con ∀/∃ (`stepIter`, `stepIter_and`, `stepIter_or`); cadena arbitraria de cuantificadores (`QT`, `redQ`, `runQ_sem`: LOGOS con alternancia cualquiera, `runQ_all`); negabinario (`wval`, `wval_horner`, `wval_append`, `wval_eq_pn` = P−N, `wval_bounds`, `wval_inj`, `wval_recur`) |
| Cook–Levin (en curso) | `Machine`, `CompileMachine`, `Config`, `Tableau`, `Circuit`, `Builder`, `Trans`, `Mux`, `Dispatch` | etapas 1–4b-3 de 7: máquina de pasos elementales, compilación a código plano (`flat_exec`), configuración como vector de bits, cláusulas y forma de fila (`rowOK_iff`), circuitos y Tseitin (`tseitin_sat_iff`), mux unario (`muxGates_val`), despacho por contador (`dispatch_row`) |

Cada módulo cita en su cabecera la fuente (p. ej. *Prop. 2.4*, *Teo. 3.4*, *Teo. 7.3*) y
el ítem del plan (`P1.8`, `P4.3`, `P14.4`, …).

## Relación con la obra de Riveros

El material de partida son los documentos de la raíz de este repositorio (`../`). El plan
de formalización (al final de este README) traduce cada resultado de la obra a un ítem
formal (`P1.1` … `P14.7`) con su fuente exacta, y este paquete lo realiza.

Cerrado: la ecuación SAT y su forma de máscara (Parte I, §2–§5), la dualidad
cubo–cláusula y COVERTRACE (Teo. 4.1, Teo. 7.3), la dispersión de Fourier de las DSOP
(Prop. 3.1(c)), el teorema de subespacios afines (Teo. 3.4) y `SAT ∈ NP`.
Abierto: **Cook–Levin** (`SAT` es NP-completo), que habilita las clasificaciones de
dureza (`P14.5`).

## Estatuto

- **[DEMOSTRADO]** — todo teorema de `Riveros/`: prueba completa verificada por el núcleo
  de Lean 4 (`#print axioms` sólo muestra `propext`, `Classical.choice`, `Quot.sound`).
- **[MODELO]** — las clases `P`, `NP`, `coNP` y las reducciones se enuncian sobre el
  modelo de máquina de `Riveros/Complexity.lean`.
- **[PENDIENTE]** — lo que falta (p. ej. etapas 4b-4 a 7 de Cook–Levin) está en el plan,
  al final de este README; nada se declara probado sin estarlo.

# Plan de formalización en Lean 4 de las Obras de Oscar Riveros

Documento vivo. Última actualización: **ronda 31** (reubicación: el plan vive ahora en `docs/PLAN_PRUEBAS_LEAN.md`; la biblioteca pasa de `lean/` a `riveros-lean/` y queda como paquete Lake importable, **sin dependencias** — sólo `Init` — con raíz `Riveros.lean`; la auditoría de axiomas y los barridos pasan a `verify/`; `scratch/` eliminado; Mathlib (7,1 GB) movido fuera del paquete a `.lean-packages/`). Ronda 30 (F14/P14.4 Cook–Levin etapa 4b-3: **despacho** — nuevo módulo `Dispatch.lean`: `dtermGates`/`dtermGates_val`, `dispatchGates` (`4m-1` puertas), **`dispatchGates_val`** (la salida es `(vars x gs)_{f pc}`: la OR sobre las ramas devuelve la de la instrucción en `pc`), **`isPc_onehot`**, **`dispatch_row`** (sobre la fila con el campo `pc` como selector), ejemplos de no vacuidad; **revisión adversarial** de los `.lean` (higiene, reconstrucción limpia, `check_axioms`, revisión de enunciados, comprobación automática de que todo identificador citado en las cabeceras existe) y **`README.md`** de la carpeta). Ronda 29 (F14/P14.4 Cook–Levin etapa 4b-2 COMPLETA: **mux unario cerrado** — `Mux.lean`: cadena OR `orChain` con **`orChain_wf`/`orChain_val`** (inducción con `gs` cuantificado dentro), `orVars`, `any_and_of_unique`, `termVars`, `muxGates` (`4m-1` puertas) y **`muxGates_val`**: la salida (variable `B + 4m - 2`) es `x.getD (bo + decUnaryAt m off x)`, el bit que la máquina lee). Ronda 28 (F14/P14.4 Cook–Levin etapa 4b-2 parcial: **puertas del mux unario** — `Mux.lean`: `gateOK_of_wfList` (la buena formación da las ecuaciones), `block_val`, `selGates` con **`selGates_val`** (el selector `j` ocupa `B + selIdx m j` y vale `isUnary off j x`), `termGates` con **`termGates_val`** (`sel_j ∧ x_{bo+j}`); falta la cadena OR que los combina). Ronda 27 (F14/P14.4 Cook–Levin etapa 4b-1: **marco composicional de circuitos** `Builder.lean` — `GateOK`/`GateWFList`, `gateSpec_neg/conj/disj/const`, `gateSpec_restrict`, **`var_agree`** (las ecuaciones de las puertas determinan el vector) — y **despacho por contador** `Trans.lean` — `isUnary`/`isPc`, **`isPc_iff_pc`**, `encBit_pc_free`, `pcBlock`, **`jmp_row`** (rama `jmp t` a nivel de fila), `absorb_row`). Ronda 26 (F14/P14.4 Cook–Levin etapa 4b-prep: **circuitos y Tseitin** — módulo `Circuit.lean` con `Gate`/`Circuit`/`vars`, `gateClauses`, `gateClauses_holds`/`gateClauses_force`, **`tseitin_sat_iff`** («la CNF de Tseitin es satisfacible respetando las entradas ↔ el circuito evalúa a `true`»); y **despacho unario** `unary_val_iff`/`pc_val_iff` en `Tableau.lean`: `pc = j` es una condición de dos bits). Ronda 25 (F14/P14.4 Cook–Levin etapa 4a/7: cláusulas y cláusulas estructurales de fila — `prefClauses`/`topClauses`/`padClauses`/`tailClauses`; `bits_of_pref` (forma forzada de un campo unario); **`rowOK_iff`** (`rowOK L D v ↔ ∃ c, WF c ∧ v = encCfg c`); módulo `Tableau.lean`). Ronda 24 (F14/P14.4 Cook–Levin etapa 3/7: configuración codificada como vector de bits — campos unarios para `pc`, cursores y contadores, longitud en unario delante de cada cinta; `decCfg_enc`, `encCfg_inj`, `reachI_stepCfg`; módulo `Config.lean`). Ronda 23 (F14/P14.4 Cook–Levin etapa 2/7: compilación de `Prog` a código plano con `pc` y pila de contadores; `flat_exec`; módulo `CompileMachine.lean`). Ronda 22 (F14/P14.4 Cook–Levin etapa 1: máquina de pasos elementales para `Prog`, `reach_exec`, cota `stepBound`; módulo `Machine.lean`). Ronda 21 (F14: complemento en P (`InP_compl`), transporte de completez (`InNPComplete_of_polyReduces`), congruencias; obstrucción de modelo documentada para `InP ∩/∪`). Ronda 20 (F4: **P4.3 COMPLETO** — Teo. 3.4 para sistemas arbitrarios: `linSys_reduce`, `linSat_reduce`, `affine_teo34_general`; F14: **clausuras** — `InP`/`InNP_sound`/`coNP` cerrados por reducciones, colapso `InNPComplete_collapse`; módulos `AffineGen.lean` y `ComplexityClosure.lean`). Ronda 19 (F4: **P4.3 parcial LISTO** — Teo. 3.4 para
sistemas de filas linealmente independientes: `linSys_satCount`, `linSys_walsh_ne_zero_iff`,
`fourierSparsity_linSys`, `affine_teo34`, `parity_teo34`; **P4.1(a) LISTO** — todo cubo es un
conjunto afín: `cube_isAffineSet`, `adsopPieces_of_isDsop`; módulo `Riveros/Affine.lean`).
Ronda 18: P4.1(c) LISTO (dispersión de Fourier de una DSOP).


- **Objetivo**: formalizar en Lean 4, en orden de dependencia, las definiciones, teoremas y
  pruebas de `knowledge/riveros/riveros_obras_completas/`.
- **Entregable de la ronda 19**: nuevo módulo `riveros-lean/Riveros/Affine.lean` (995 líneas): `vxor`,
  `sumAll_vxor`, `sumAll_fubini`, `sumAll_ind`, `prodFin`/`prodFin_ind`/`prodFin_const_mul`,
  **`sumAll_prodFin`** (expansión del producto), `one_add_eps_sign`, `maskV`/`dot_maskV`/`sign_maskV`,
  `sumRows`/`sign_sumRows`, `epsProd`/`termFactor`, **`ind_mul_prodFin`**, **`walsh_ind_mul`**
  (colapso de la transformada a una suma sobre subconjuntos), **`linSys_walsh_mul_value`**
  (`f̂(sumRows r s) = ±2^{n−k}`), `linSys_walsh_eq_zero`, `inRows`,
  **`linSys_walsh_ne_zero_iff`** (soporte = espacio de filas), `rowsIndep_k_le_n`,
  **`linSys_satCount`** (`|H| = 2^{n−k}`), **`fourierSparsity_linSys`** (`s(1_H) = 2^k`),
  **`affine_teo34`** (Teo. 3.4 con dimensión `d = n − k`), `cubeSys`/`cubeSys_linSat`,
  **`cube_isAffineSet`** (Prop. 3.1(a)), `AdsopPieces`/`adsopPieces_one`/**`adsopPieces_of_isDsop`**,
  **`parity_teo34`** y 4 `example` por `decide`.
- **Entregable de la ronda 18**: módulo `riveros-lean/Riveros/FourierSparsity.lean`
  (673 líneas): `fixedCount` (`k(p)`), `suppIn`, **`walsh_cubeInd_eq`** (espectro exacto
  de un cubo), `fourierSparsity` (`s(f)`), **`fourierSparsity_cubeInd`** (`s = 2^{k(p)}`),
  `walsh_list_sum`, `cubeInd_sum_eq_cov`, `walsh_famInd`,
  **`fourierSparsity_le_of_disjFam`** (Prop. 3.1(c): `s ≤ Σ_j 2^{|P_j|}`),
  `fourierSparsity_isDsop`, `fourierSparsity_trace_le`, **`fourierSparsity_clauseInd`**
  (Teo. 3.3: cláusula de ancho `w` ⟹ `2^w` coeficientes no nulos).
- **Decisión [METAFORMAL] (ronda 24)**: los números de la configuración (`pc`, cursores, contadores, longitudes) se codifican en **unario** y cada cinta lleva su longitud en unario delante del contenido rellenado a `L`. Razón: con el unario la transición de la máquina plana es local (un bit de la fila `t+1` depende de a lo sumo 2 bits de la fila `t`), y la longitud delante hace inyectiva la codificación de cintas de longitud variable (`decCfg_enc`).
- **Decisión [METAFORMAL] (ronda 14, elección de diseño pedida por el investigador)**:
  en vez de simular el testigo con la pila, se añaden al estado dos registros: el
  **testigo** (`wit`, `wread`, sólo lectura) y una **bandera** (`flag`). Razón: un
  verificador NP lee instancia y testigo a la vez; con un solo registro habría que
  malabarear con la pila y las cotas de los bucles (`Bound.auxLen`) se contaminarían.
  Es la opción que conviene a todos los ítems posteriores (Cook–Levin incluido).
- **Decisión [METAFORMAL] (ronda 12, a petición del investigador)**: se construye el
  modelo de computación para poder **enunciar y verificar** los teoremas de complejidad.
  Se elige una **máquina de pila con coste unitario** (operaciones elementales finitas,
  composición, bifurcación y bucles acotados `rep`/`repN`), no una máquina de Turing.
- **Decisión [METAFORMAL] (ronda 13, corrección del modelo)**: `repN` ya no toma una
  función arbitraria `St → Nat` sino una **cota de longitud** (`Bound`: `inputLen`,
  `auxLen`, `readPos`). Con `St → Nat` arbitraria el programa podría calcular gratis una
  función cualquiera y las cotas de tiempo serían vacuas; la lista blanca cierra ese
  agujero.
- **Estatuto de cada ítem** (etiqueta propia del marco, más el estado de formalización):
  - estatuto matemático: `[DEMOSTRADO]`, `[MODELO]`, `[CONJETURA]`, `[METAFORMAL]` (los del corpus);
  - estado Lean: `LISTO` (compila sin `sorry`, sin axiomas añadidos), `EN CURSO`,
    `PENDIENTE`, `BLOQUEADO` (requiere Mathlib o un desarrollo previo grande).

---

## 1. Entorno y decisión sobre Mathlib

**Estado actual (ronda 2, con red): Lean 4.37.1 vía `elan` + Mathlib `v4.37.1` con oleans de caché.**

| Hecho | Estado |
|---|---|
| `elan` 4.5.0 en `%USERPROFILE%\.elan`; shims `lean.exe`/`lake.exe` en `%USERPROFILE%\.elan\bin`, añadido al PATH de usuario | operativo |
| Toolchain `leanprover/lean4:v4.37.1`, fijada en `riveros-lean/lean-toolchain` | instalada |
| Paquete `riveros` en `riveros-lean/` (Lake): `[[lean_lib]] name = "Riveros"`, `roots = ["Riveros"]` (raíz `Riveros.lean`), **sin `require`**: los 33 módulos sólo importan `Init` | operativo |
| Mathlib v4.37.1 (7,1 GB) sacado del paquete: está en `.lean-packages/packages` (ronda 31). No lo usa ningún módulo; se puede devolver a `riveros-lean/.lake/` si se quiere reenganchar (ver `.lean-packages/README.md`) | fuera del paquete (metafactual de entorno) |
| Ronda 1 (histórica, sin red): Lean 4.37.1 reparado a mano en `Documents\Apps\lean`; decisión «solo Lean core» | sustituida |
| Disco | 1.51 GB libres en C: tras la instalación |
| Verificación | `lake build` dentro de `riveros-lean/`; `lake env lean verify\archivo.lean`; `#print axioms` |

Las definiciones siguen construidas sobre `Nat`, `Bool`, `List`, `Fin`, `Option` y `Nat.testBit`
(sin Mathlib), así que `riveros-lean/Riveros/SATEquation.lean` compila también con `lean` a
secas: `lean riveros-lean/Riveros/SATEquation.lean` sale 0. Por eso el paquete **no requiere
Mathlib**: Mathlib queda aparcado en `.lean-packages/` por si se quiere conectar los mismos
enunciados con `Finset`, `Real`, `MeasureTheory`, etc., sin reescribir la base.

### Cómo se verifica todo (reproducible)

```powershell
cd riveros-lean
lake build                                  # compila la lib Riveros (33 módulos + raíz, 71 jobs)
lake env lean verify\verify_cubediff.lean   # barrido exhaustivo de CubeDiff (n <= 4)
lake env lean verify\check_axioms.lean      # 872 declaraciones, sin sorryAx
```

Para usar la biblioteca desde otro proyecto Lean (como se hace con Mathlib), en el
`lakefile.toml` del consumidor:

```toml
[[require]]
name = "riveros"
path = "../riveros-lean"
```

y en el código `import Riveros`. Comprobado con un proyecto de humo: `import Riveros`
resuelve los 33 módulos y permite probar teoremas nuevos (ronda 31).

Si `lean`/`lake` no aparecen en la sesión, abrir consola nueva (elan escribió el PATH de usuario)
o anteponer `$env:Path = "$env:USERPROFILE\.elan\bin;$env:Path"`.

Salida esperada de `lake build`:

```
Build completed successfully (71 jobs).
```

Salida esperada de `verify\verify_cubediff.lean` (ronda 5):

```
(9, 0) (81, 0) (729, 0) (6561, 0)      -- cobertura + disjunción, todos los pares
(7, 0) (49, 0) (343, 0) (2401, 0)      -- cota |U| <= diffCount, pares compatibles
(1, 0)                                  -- contraejemplo de cota sin hipótesis: (|U|, diffCount)
```

Axiomas: `riveros-lean/verify/check_axioms.lean` imprime `#print axioms Riveros.SAT.mask_testBit` →
`[propext, Classical.choice, Quot.sound]`; no aparece `sorryAx`. No hay `sorry` en el archivo.

---

## 2. Convenciones de formalización (fijas en todo el proyecto)

1. **Asignaciones**: `Assignment n := Fin n → Bool`, con `true` = 1, `false` = 0.
2. **Posición binaria** (`Def. 2.1` de *sat-equation-generalized*):
   `pos a = Σ_{i<n} [a i]·2^{n-1-i}`, definida recursivamente bit más significativo primero.
3. **Literales/cláusulas**: `Clause n := Fin n → Option Sign` (`Sign := pos | neg`); una
   cláusula es falsa si todos sus literales presentes son falsos (`clauseFalse`).
4. **CNF**: `CNF n := List (Clause n)`; `falsifies F a := F.any (clauseFalse · a)`.
5. **Entero de la Ecuación SAT** (`mask`): suma de `2^{pos a}` sobre las asignaciones con
   `p a = true`. La suma no acarrea porque las posiciones son distintas (`pos_inj`) y las
   potencias se suman en exponentes dos a dos distintos (`testBit_powSum`).
6. **Nombre de los teoremas Lean**: `Riveros.SAT.<nombre>`; cada módulo lleva en su cabecera
   la fuente (documento, número de teorema) y el estatuto.
7. **Cierre de un ítem**: compila con `lean`, sin `sorry`, y `#print axioms` no añade axiomas
   distintos de `propext`, `Classical.choice`, `Quot.sound`.

---

## 3. Grafo de dependencias (fases)

```
F1 Núcleo SAT (bits, máscara, cláusulas)
 ├─ F2 Paridad / Thue–Morse
 ├─ F3 COVERTRACE-SAT (subcubos disjuntos)
 │    └─ F4 Complejidad de representaciones / consultas comprimidas
 ├─ F5 Elevación prima (N_F^+, N_F^-, perfil, ω, τ, μ)
 │    └─ F6 Aritmética modular y sombras
 │    └─ F7 Leyes log2 (síntesis)
 ├─ F8 Walsh/Fourier y cotas espectrales
 │    └─ F9 HESS (linealización, umbral B)
 ├─ F10 Simetría, rango y compresión (Burnside firmado, HAMPATH)
 ├─ F11 GET / geometría epistémica tensorial  [requiere análisis/medida ⇒ Mathlib]
 ├─ F12 Otras geometrías epistémicas [MODELO]
 └─ F13 Manuscritos: normalización certificada, conocimiento finito, Zhang/ECDLP
```

Regla de orden: **un ítem solo empieza cuando todos sus "depende de" están `LISTO`**
(salvo los que se marcan `BLOQUEADO` por Mathlib).

---

## 4. Tabla maestra (orden de trabajo y estado)

Leyenda de estado: `LISTO` · `PENDIENTE` · `BLOQUEADO` (necesita Mathlib o desarrollo mayor).

### F1 — Núcleo SAT (documentos: *A Unique Encoding…*, *sat-equation-generalized*, *Conexiones SAT–COVERTRACE*)

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P1.1 | `pos`, `pos_lt`, `pos_inj`: la posición binaria inyecta `Assignment n` en `[0, 2^n)` | Def. 2.1, Thm 5.1 | — | **LISTO** |
| P1.2 | `allAssignments`: enumeración exhaustiva (`mem_`) y sin repeticiones (`nodup_`) | preliminares | — | **LISTO** |
| P1.3 | Suma de potencias de 2 en exponentes distintos: `testBit_powSum`, `testBit_add_two_pow`, `lt_two_pow_of_testBit_false` | lema interno (no-carry) | P1.1 | **LISTO** |
| P1.4 | Cláusulas: `clauseFalse`, `falsifies`, equivalencias `…_eq_true` | Def. 2.2–2.4, §2 | — | **LISTO** |
| P1.5 | `mask`, `mask_testBit` (Ec. SAT generalizada, forma de bit), `mask_inj` (unicidad), `satEquation_bit`, ejemplos §6 (18, 12, 28) por `decide` | Thm 5.1; Thm 3.1(b); §6 | P1.1–P1.4 | **LISTO** |
| P1.6 | `popcnt` (peso de Hamming) y `popcnt (mask p) = #(filter p allAssignments)`; `#SAT(F) = 2^n − popcnt S(F)` | Thm 3.1(c)(d) | P1.5 | **LISTO** |
| P1.7 | `mask_or`: `mask p .lor mask q = mask (p ∥ q)` (semántica de `Nat.lor` por `testBit`); equivalencia con la definición OR del artículo | Def. 2.3; Thm 3.1; Thm 4.1(b) | P1.5 | **LISTO** |
| P1.8 | Forma cerrada de la máscara de cláusula: `S_C = 2^{B(C)}·Π_{i∈M_C}(1 + 2^{2^{n−i}})` | Prop. 2.4 | P1.5 | **LISTO** |
| P1.9 | Subcubos `Q(p(C))` y región prohibida `U(F)`; `#SAT = 2^n − |U(F)|`; coherencia de `pos` con la suma `Σ a_i 2^{n−1−i}`; volumen `|Q(p)| = 2^{#libres}` | Def. 2.1–2.3; Rem. 2.5 | P1.5 | **LISTO** |
| P1.10 | Dualidad acarreo–disyunción: suma aritmética = OR ⇔ exponentes dos a dos distintos | Thm 4.1 | P1.7 | **LISTO** |
| P1.11 | Forma cerrada de `mask` para CNF: `mask (falsifies F) = ⋁_C mask (clauseFalse C)` | Thm 3.1(b), Cor 3.2 | P1.7, P1.8 | **LISTO** (`mask_falsifies` + `clauseMask_eq_mask`) |

### F2 — Paridad y Thue–Morse

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P2.1 | `par`, `t(k)=par(popcnt k)`; lema de volteo `t(k xor 2^j) = 1 − t(k)` | Lema 5.1 | P1.6 | **LISTO** |
| P2.2 | `S(F_n)` es el número de Thue–Morse: `testBit k S = t(k)` | Thm 5.2(a) | P2.1, P1.5 | **LISTO** |
| P2.3 | Ningún subcubo con coordenada libre es monocromático para la paridad | Lema 6.1 (Parte I) | P2.1 | **LISTO** |
| P2.4 | Cota inferior DSOP para la paridad: `χ⊔(O_n) ≥ 2^{n−1}`; fragmentación de COVERTRACE | Thm 6.2, Cor 6.3 | P2.3 | **LISTO** |
| P2.5 | `popcnt(S_n) = 2^{n−1} = χ⊔(O_n)`; recursión de `S_n` | Thm 5.2(b)(c) | P1.6, P2.4 | **LISTO** (`popcnt_parityMask`, `parityMask_succ`) |

### F3 — COVERTRACE-SAT (subcubos disjuntos)

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P3.1 | Cubos/subcubos `Q(p)`, `vol`, `CubeDiff`, `AddCube`; cota de tamaño de una diferencia | §2, Lema 3.2 (Parte I) | P1.9 | **LISTO** (`Q(p)`, `vol`, `CubeDiff`, cota, `AddCube`) |
| P3.2 | Invariante y correctitud: `Cov(U_t) = ⋃_{j≤t} Q(p(C_j))`, disjunción, `y_t = 2^n − |Cov(U_t)|` | Thm 4.1 (Parte I) | P3.1 | **LISTO** (`cov_trace`, `disjFam_trace`, `satCount_eq_sub_volSum`) |
| P3.3 | Tiempo y espacio parametrizados; extracción de testigo | Prop. 4.2, Prop. 5.2 | P3.2 | **LISTO** (`witness_not_cov`, `covCount_sum`, `witnessWork_le`, `trace_length_eq_workT`, `workT_replicate`) |
| P3.4 | COVERTRACE compila `¬F` en DSOP exacta | Thm 7.3; Prop. 7.2 | P3.2 | **LISTO** (`falsifies_eq_terms`, `trace_isDsop`, + consultas CT/CE/CD/SAT) |
| P3.5 | Codificación exacta del predicado SAT vía subcubos y certificado poliédrico | Thm 4.1, 4.3 (Parte II) | P3.2 | PENDIENTE |
| P3.6 | Certificado de paridad / límite para CNF planas | Thm 8.3; Prop. 8.2 | P3.5 | PENDIENTE |
| P3.7 | Colapso condicional de PH bajo compilador DSOP uniforme polinómico | Thm 7.4 (Parte I) | P3.4 | PENDIENTE (condicional; requiere modelo de complejidad) |

### F4 — Complejidad de representaciones y consultas comprimidas

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P4.1 | Inclusiones básicas DSOP/ADSOP/ZDD/Fourier | Prop. 3.1 (Complejidad de representaciones) | P3.4 | **EN CURSO**: (a) **LISTO** (ronda 19: `cube_isAffineSet`, `adsopPieces_one`, `adsopPieces_of_isDsop`), (c) **LISTO** (ronda 18: `fourierSparsity_cubeInd`, `fourierSparsity_le_of_disjFam`, `fourierSparsity_clauseInd`); falta (b) ZDD |
| P4.2 | Cláusula ancha (`U(C)` es un cubo) | Thm 3.3 | P1.9 | **LISTO** (`clause_isDsop`, `chiDsop_clause_one`, `clause_satCount`; espectro exacto `2^w`: `fourierSparsity_clauseInd`, ronda 18; la parte «A = 1» es P4.3) |
| P4.3 | Subespacio afín y Fourier | Thm 3.4 | P8.1 | **LISTO** (rondas 19-20): `Affine.lean` (filas independientes: `affine_teo34`, `fourierSparsity_linSys`, `linSys_satCount`, `linSys_walsh_ne_zero_iff`, `parity_teo34`) + `AffineGen.lean` (sistemas arbitrarios: `linSys_reduce`, `linSat_reduce`, `affine_teo34_general`, `linSat_satCount_dichotomy`, `linSat_fourierSparsity_dichotomy`, `linSys_dim_unique`, `linSys_mem_iff_zero`, `linSys_indep_consistent`) |
| P4.4 | Composición por regiones; puerta trasera heterogénea; treewidth de residuos | Thm 4.2, Thm 5.2, Prop. 5.4 | P4.1 | PENDIENTE |
| P4.5 | Contención de un cubo (coNP-completo) y verificación de DSOP | Thm 7.3, Cor 7.4 | P3.4 | **LISTO (parte sin modelo)** (`containment_total_iff_unsat`, `covers_iff_covCovers_and_contain`, `verifyDsop_sound/complete`); la clasificación coNP queda fuera: exige modelo de computación (ver §7) |
| P4.6 | Consultas: bit (Prop. 3.1), bloque (Prop. 3.3), ecuación SAT (Thm 4.1), DSOP ⇔ DF-CNF (Thm 4.3), acarreo cero (Cor. 4.4) | Consultas comprimidas | P1.5, P3.4 | **LISTO** (`bit_query`, `assignOf_block`, `mask_testBit` [F1], `chiDsop_iff_chiDfcnf`, `mask_eq_sum_of_cover`) |

### F5 — Elevación prima y aritmética modular

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P5.1 | Primos, primorial `P_n`, `N_F^+ = ∏_{k∈Fals(F)} p_k`, `N_F^- = P_n / N_F^+`; isomorfismo de Boole (divisores ↔ subconjuntos) | Lema 3.1 (reducción SAT→FACT) | P1.5 | PENDIENTE |
| P5.2 | `N_F^+·N_F^- = P_n`; `N_F^+ = rad(M_F)`; OR ↔ radical (`lcm`, `rad`) | Lema 3.2 | P5.1 | PENDIENTE |
| P5.3 | Perfil de violaciones: `v_{p_k}(M_F) = v_F(k)` | Prop. 3.3 | P5.1 | PENDIENTE |
| P5.4 | Conteo de modelos: `ω(N_F^-) = log2 τ(N_F^-)` y `τ(N_F^-) = 2^{#SAT(F)}` | Thm 2.1 (anexo), Thm 1 | P1.6, P5.1 | PENDIENTE |
| P5.5 | Identidades aritméticas con `ω, τ, μ`; paridad `#SAT` como `μ(N_F^-)` (signo) | Thm 2.1 (aritmética modular) | P5.4 | PENDIENTE |
| P5.6 | Recuperación de la tabla (anexo Thm 2.1) y perfil completo (Thm 3.1); `FACT ∈ FP ⇒ …` (condicional) | Anexo Thm 2.1, 3.1, 4.1, 4.2 | P5.3 | PENDIENTE |
| P5.7 | Sombra modular del perfil (Teo 3.1), reconstrucción exacta (Prop 3.3), obstáculo del radical (Prop 4.1, 4.2) | Aritmética modular, §3–4 | P5.3 | PENDIENTE |
| P5.8 | Leyes `log2`: dirección, forma cerrada, conservación de masa, exceso, partición, curvas, simetría de divisores, densidad del perfil, disociación, separación, logaritmo graduado | Síntesis unificada (N1–N9) | P5.4 | PENDIENTE |

### F8 — Walsh/Fourier y cotas espectrales

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P8.1 | Transformada de Walsh–Hadamard de `f : {0,1}^n → ℝ`, coeffs `f̂(α)`, Parseval | §6 Parte II; HESS §3 | — | **LISTO** sobre `Int` (`Walsh.lean`: `walsh`, `orthogonality`, `walsh_inversion`, `parseval`) |
| P8.2 | Cota espectral `χ⊔ ≥ 2^d max |f̂(α)|`; desigualdades asociadas | Lema 9.2, Prop. 9.4, Cor. 9.5, Thm 3.2 | P8.1 | PENDIENTE |
| P8.3 | Factorización de Walsh del vector de pesos y lectura espectral de Thue–Morse | Lema 6.1, Cor. 6.2 (Conexiones) | P8.1, P2.2 | PENDIENTE |
| P8.4 | DSOP como rango tensorial no negativo | Prop. 10.1 (Parte I) | P8.1 | PENDIENTE |

### F9 — HESS

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P9.1 | Identidad de Fourier de una cláusula (`P_S(y)=1 ⇔ …`) y teorema global para 3-CNF | Lema 2.x (`lem:clause`), Thm 2.x (`thm:identity`) | P8.1 | **LISTO** (`subSum_parity`, `clause_identity`, `hess_identity`) |
| P9.2 | `score = 2^{K−1}·sat`; umbral exacto `B = W − 2^{K−1}m`; equivalencia de objetivos | Cor. `cor:objective`, `prop:size` | P9.1 | **LISTO** (`hess_identity`, `hessU_eq`, `hessU_eq_B_iff_models`, `cor_objective_score/_U`; `prop:size`: `eqCount_le_seven`/`occCount_le`) |

Nota de alcance [METAFORMAL] (ronda 10): los ítems P9.3 (sonoridad/terminación del motor) y
P9.4 (estudio empírico de 624 instancias contra SLIME) **se retiran del plan** por decisión
del investigador: no forman parte del alcance de formalización. El motor es ingeniería y el
estudio es [VERIFICADO-COMPUTACIONAL], no teorema.

### F10 — Simetría, rango y compresión

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P10.1 | Acción firmada de `H_n` sobre `{0,1}^n`; cociente por `Aut(F)` | Teo 1 | P1.5 | PENDIENTE |
| P10.2 | Puntos fijos de una permutación firmada; Burnside firmado | Teo 2, Cor 3 | P10.1 | PENDIENTE |
| P10.3 | Bloques del tensor: descomposición exacta por bloques, espectro plano, conteo por mitades | Teo 5, Cor 6, Teo 7, Cor 8 | — | PENDIENTE |
| P10.4 | HAMPATH ⇔ `p(G) = 1` (programación dinámica exacta) | Lema 10, Teo 11 | — | PENDIENTE |
| P10.5 | Dureza de SAT-ORBIT (condicional/informal) | Teo 4 | P10.1 | PENDIENTE |

### F11 — GET: geometría epistémica tensorial

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P11.1 | Match exacto literal–tensor; composición con tensores de copia; coherencia booleana | `prop:match`, `prop:copia`, `prop:coherencia` | P1.5 | PENDIENTE (parte finita: viable en core) |
| P11.2 | Alfabeto efectivo finito (`lem:finitud`), precio `q`-ario (`lem:etiquetaq`), transporte (`lem:transporte`), planitud (`prop:planitud`) | GET §2–4 | P11.1 | PENDIENTE |
| P11.3 | Ley del ancho medio: `δ(S) = H(Δ_S(2)) = W(conv S)`; casos cerrados; cubo y subcubos; `teo:cubo-general` | `def:funcional`, `teo:ancho-medio`, `cor:dos-puntos`, `cor:cubo`, `teo:cubo-general` | — | **BLOQUEADO** (geometría convexa, medida, integral ⇒ Mathlib) |
| P11.4 | Paridad: fórmula exacta `W(PAR^n) = n − π/(2n) + O(n^{-2})` y precios de la paridad | `cor:paridad-exacta`, `cor:asintotica`, `teo:paridad` | P11.3 | **BLOQUEADO** (análisis real, π) |
| P11.5 | Rigidez epistémica y curvatura de recursos | `teo:rigidez`, `teo:kappaR` | P11.3 | BLOQUEADO |

### F12 — Otras geometrías epistémicas y documentos de modelo

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P12.1 | Epistemic Geometry (marco, curvatura, trilema 8.7, obstrucción 8.8) | `epistemic_geometry_riveros` | — | PENDIENTE |
| P12.2 | Epistemic Geometry of Closure (SCE-IM, fases, zipper) | `Epistemic_Geometry_of_Closure` | P12.1 | PENDIENTE |
| P12.3 | Continuous Epistemic Geometry (semántica continua, Hoeffding, barrera 2^n) | `continuous_epistemic_geometry` | — | PENDIENTE (probabilidad ⇒ Mathlib) |
| P12.4 | Coherent Flow (islas, balance detallado, curvatura KL) | `coherent_flow_companion` | — | PENDIENTE (análisis ⇒ Mathlib) |
| P12.5 | Epistemic Closure Nets (red tipada, holonomía, cociclos) | `Epistemic_Closure_Net` | P12.1 | PENDIENTE |
| P12.6 | Physical Observer Geometry (holonomía de protocolo) | `Physical_Observer_Geometry` | P12.1 | PENDIENTE |
| P12.7 | Locality, Soft Causal Cones (Lieb–Robinson, Duhamel) | `Locality_Soft_Causal_Cones` | — | PENDIENTE (operadores ⇒ Mathlib) |
| P12.8 | TCOC (conservación de óptimos, transferencia) | `tcoc_riveros` | P1.5 | PENDIENTE |
| P12.9 | Autorreferencia Segura (velocidad crítica, tubos invariantes) | `Autorreferencia Segura` | — | PENDIENTE (EDO/análisis ⇒ Mathlib) |

### F13 — Manuscritos restantes

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P13.1 | Conocimiento finito es SAT: planificación, certificados, traza del verificador, caracterización de RE, horizonte | `Conocimiento_Finito_es_SAT` | — | PENDIENTE |
| P13.2 | Normalización certificada: Teo 1.1, límite de paridad, Teo 7.2 (`P=NP` condicional) | `Normalizacion_Certificada_P_vs_NP` | P2.4, P13.1 | PENDIENTE |
| P13.3 | Lema 6.1 de Zhang: `ℤ[i]`, `J_ℚ ≤ J_ℤ ≤ J_01`, `(B^h+3)/4` ecuaciones, cota lineal en `h`, cobertura `≤ B/2` | `Cubrimiento_Disjunto_Lema_6_1` | — | PENDIENTE (aritmética exacta; viable en core) |
| P13.4 | ECDLP: constantes `2√2`, cota inferior `κ ≥ 2√Av`, variante certificada | `NOTA_ECDLP` | P13.3 | PENDIENTE |
| P13.5 | PQC (auditoría de estándares NIST-2024) | `PQC_auditoria` | — | [VERIFICADO-COMPUTACIONAL]; fuera del alcance Lean |

### F14 — Modelo de computación (base para los teoremas de complejidad del corpus)

| Id | Ítem | Fuente | Depende de | Estado |
|---|---|---|---|---|
| P14.1 | Máquina de pila de coste unitario: `St`, `Op` (15 operaciones), `Cond`, `Prog` (`act/seq/ift/rep/repN`), `Prog.run`, `Prog.cost`, `iterCost_le` | — (base) | — | **LISTO** |
| P14.2 | Clases y reducciones: `DecidesInTime`, `InP`, `InNP`, `InCoNP`, `IsPolyComputable`, `PolyReduces`, `NPHard`, `InNPComplete`; `P ⊆ NP` (`InP_subset_InNP`), `P ⊆ coNP` (`InP_subset_InCoNP`); ejemplo en P (`containsTrue_inP`) | — (base) | P14.1 | **LISTO** |
| P14.3 | Codificación de instancias `CNF n ↔ Word` y `SAT ∈ NP` (verificador de asignaciones) | — (base) | P14.2 | **LISTO** (`satVerifier_inst`, `satVerifier_inst_sat`, `verLang_inNP`: `InNP verLang`, ronda 17) |
| P14.4 | Cook-Levin: SAT es NP-completo | - (clásico) | P14.3 | **EN CURSO** (rondas 22-30, etapas 1-4b-3/7: `Machine.lean`; `CompileMachine.lean` `flat_exec`; `Config.lean` vector de bits, `reachI_stepCfg`; `Tableau.lean` `rowOK_iff`, `pc_val_iff`; `Circuit.lean` `tseitin_sat_iff`; `Builder.lean` `var_agree`; `Trans.lean` `isPc_iff_pc`, `jmp_row`; `Mux.lean` **`muxGates_val`**; `Dispatch.lean` **`dispatch_row`**; faltan 4b-4 (las ramas `doOp`/`br`/`enter`/`loopStep`), el constructor, la corrección y el ensamblaje) |
| P14.5 | `R ⊆ U(F)` es coNP-completo (Teo 7.3) y verificación de DSOP (Cor 7.4), ya con el modelo | Parte I §7.1 | P14.2, P4.5 | PENDIENTE (enunciado posible ya; falta P14.4 o una reducción directa) |
| P14.6 | Teo 4.3 en forma de mínimo y Teo 7.4 (colapso) | Consultas §4.2; Parte I §7.3 | P14.2 | **EN CURSO**: mínimo hecho (ronda 13); la parte `P` de Teo 7.4 LISTO (ronda 20: `InP_of_NPHard`, `InNPComplete_collapse`, `InP_of_InCoNPComplete`, `InCoNP_subset_InP_of_NPComplete`); la parte `PH = P` (Toda) no es enunciable en el modelo (no hay Σₖᵖ/PH) |
| P14.7 | Teo 7.2 de normalización certificada (`P = NP` condicional) | `Normalizacion_Certificada_P_vs_NP` | P14.2, P13.1 | PENDIENTE |

---

## 5. Fase 1 en detalle: lo que ya está LISTO

Archivos (ronda 18): `riveros-lean/Riveros/SATEquation.lean` (720 líneas), `ClauseMask.lean` (327),
`Parity.lean` (545), `Cubes.lean` (217), `MaskAlgebra.lean` (177), `CubeVolume.lean` (219),
`CubeDiff.lean` (860), `AddCube.lean` (609), `Witness.lean` (612), `Dsop.lean` (306),
`CubeInter.lean` (168), `Query.lean` (145), `Dfcnf.lean` (302), `Walsh.lean` (731),
`Hess.lean` (714), `Contain.lean` (261), `Complexity.lean` (524), `Encoding.lean` (294),
`SatVerifier.lean` (1260), `FourierSparsity.lean` (673) = **9703 líneas**; todos
`import Init` o cadena desde él, sin Mathlib, y compilan con `lake build` (43 jobs).

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `pos` | `pos a = (if a 0 then 2^n else 0) + pos (a ∘ succ)` | Def. 2.1 |
| `pos_lt` | `pos a < 2^n` | lema auxiliar |
| `pos_inj` | `pos a = pos b → a = b` | lema auxiliar |
| `consAssign`, `allAssignments` | enumeración de todas las asignaciones | §2 |
| `mem_allAssignments` | `a ∈ allAssignments n` | §2 |
| `nodup_allAssignments` | `(allAssignments n).Nodup` | §2 |
| `powSum` | `Σ_{e ∈ l} 2^e` | lema interno |
| `testBit_add_two_pow` | si `x.testBit e = false`, `(x + 2^e).testBit j = (j=e) ∨ x.testBit j` | lema de no-acarreo |
| `testBit_powSum` | `l.Nodup → (powSum l).testBit j = decide (j ∈ l)` | lema de no-acarreo |
| `clauseFalse`, `clauseFalse_eq_true` | cláusula falsa ⇔ todo literal presente es falso | Def. 2.2–2.4 |
| `falsifies`, `falsifies_eq_true` | `a` falsifica `F` ⇔ existe cláusula falsa | Def. 2.3 |
| `mask` | `mask n p = Σ_{a : p a} 2^{pos a}` | Def. 2.3 / Thm 5.1 |
| `nodup_mask_exponents` | los exponentes de `mask` son dos a dos distintos | lema auxiliar |
| **`mask_testBit`** | **`(mask n p).testBit (pos a) = p a`** | **Thm 5.1; Thm 3.1(b)** |
| `mask_inj` | `mask n p = mask n q → ∀ a, p a = q a` (unicidad) | Thm 5.1 (unicidad) |
| `satEquation_bit` | `(mask n (falsifies F)).testBit (pos a) = falsifies F a` | Thm 5.1 (caso CNF) |
| `popcnt` | peso de Hamming: `countP (· testBit) (range (x+1))` | Thm 3.1(c) |
| `satCount` | `#SAT` de un predicado: `(filter p allAssignments).length` | Thm 3.1(d) |
| `lt_two_pow_self`, `pow_le_powSum` | `e < 2^e`; `e ∈ l → 2^e ≤ powSum l` | lemas auxiliares |
| `countP_or_disjoint`, `countP_range_eq`, `countP_mem_range` | conteo de pertenencia sobre `range N` | lemas auxiliares |
| **`popcnt_powSum`** | `l.Nodup → popcnt (powSum l) = l.length` | no-acarreo |
| **`popcnt_mask`** | `popcnt (mask n p) = satCount n p` | **Thm 3.1(c)** |
| `length_allAssignments` | `(allAssignments n).length = 2^n` | §2 |
| `satCount_add_complement` | `satCount n (¬p) + satCount n p = 2^n` | Thm 3.1(d) |
| **`satCount_add_popcnt`** | `#SAT(F) + popcnt S(F) = 2^n` | **Thm 3.1(d)** |
| `satCount_eq_sub` | `#SAT(F) = 2^n − popcnt S(F)` | Thm 3.1(d) |
| `mask_testBit_exists` | `(mask n p).testBit j = true ↔ ∃ a, pos a = j ∧ p a = true` | Thm 3.1(b) |
| **`mask_or`** | `mask p .lor mask q = mask (fun a => p a \|\| q a)` | **Thm 3.1(b)** |
| `orPow`, `orPow_testBit`, `orPow_le_powSum`, `add_two_pow_eq_or`, `orPow_cons_of_mem` | OR de potencias: bit `j` = `j ∈ l`, y `orPow l ≤ powSum l` | Thm 4.1 |
| **`powSum_eq_orPow_iff`** | `powSum l = orPow l ↔ l.Nodup` | **Thm 4.1** |
| `mask_false`, **`mask_falsifies`** | `mask n (falsifies F) = foldr (· \|\|\| ·) 0 (map (mask n ∘ clauseFalse) F)` | **Thm 3.1(b), Cor 3.2 (forma OR)** |
| 3 `example` (`decide`) | §6: `S = 18`, `S = 12`, `S = 28` | §6.1–6.3 |
| 5 `example` (`decide`) | §6.1–6.3 con `popcnt`/`satCount`; `mask_or` en §6.1; `powSum` vs `orPow` | Thm 3.1, Thm 4.1 |

Estado: **LISTO** (F1: P1.1–P1.11 completos, incluido el volumen `|Q(p(C))| = 2^{|M_C|}`
en `CubeVolume.lean`).
Compila; `#print axioms` de las declaraciones da `[propext, Classical.choice, Quot.sound]`,
sin `sorryAx`.

### Módulo `riveros-lean/Riveros/ClauseMask.lean` (311 líneas) — P1.8 / P1.9

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `reqBit`, `litFalse_eq_true_iff` | bit que hace falso un literal; `litFalse s v = true ↔ v = reqBit s` | Def. 2.3 |
| `clausePattern` | patrón `p(C)` como `Fin n → Option Bool` | Def. 2.2–2.3 |
| **`clauseFalse_iff_cube`** | `clauseFalse C a = true ↔ ∀ i b, clausePattern C i = some b → a i = b` (subcubo `Q(p(C))`) | Def. 2.2 / Thm 4.1(a) |
| `bitVal`, `clauseBase` | `B(C) = Σ_{i : C i ≠ none} r_i(C)·2^{n-1-i}` | Def. 2.4 |
| `absentWeights` | pesos `2^{n-1-i}` de las variables ausentes `M_C` | Def. 2.2 |
| **`clauseMask`** | `2^{B(C)} · Π_{e ∈ M_C} (1 + 2^e)` | **Prop. 2.4 / §3** |
| `powSum_append`, `powSum_map_add`, `pos_consAssign`, `powSum_map_consAssign`, `map_pos_consAssign` | lemas de desplazamiento de `powSum` | — |
| **`mask_succ`** | `mask (n+1) p = mask n (p∘consAssign false) + 2^{2^n}·mask n (p∘consAssign true)` | lema estructural |
| `clauseHead`, `clauseFalse_consAssign`, `clauseHead_none/pos/neg` | descomposición de la cláusula en variable 0 y cola | — |
| **`clauseMask_eq_mask`** | `clauseMask n C = mask n (clauseFalse C)` | **Prop. 2.4 / Thm 4.1(a)** |
| `forbidden`, `card_forbidden`, **`sat_eq_sub_card`** | `U(F) = {a : falsifies F a}`; `|U(F)| = popcnt S(F)`; `#SAT(F) = 2^n − |U(F)|` | **Thm 4.1(b)** |
| `finSum`, `finSum_congr` | suma sobre `Fin n` (sin Mathlib) | — |
| **`pos_eq_sum`** | `pos a = Σ_i [a i]·2^{n-1-i}` | **Def. 2.1 (coherencia)** |
| 4 `example` (`decide`) | §6.1 `S_C = 2`, `S_C = 16`; §6.2 `S_C = 12`; §6.3 `12 \|\|\| 16 = 28` | §6 |

Pendiente de P1.9: volumen del subcubo `#(filter (inCube C) allAssignments) = 2^{|M_C|}`.

---

### Módulo `riveros-lean/Riveros/Parity.lean` (545 líneas) — F2: P2.1, P2.2, P2.5

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `xorFold`, `parity` | `parity a = x_1 ⊕ ⋯ ⊕ x_n` | §5 |
| `parity_consAssign`, `…_false`, `…_true` | `parity (consAssign b a) = b ⊕ parity a` | — |
| `ones`, `hw` | exponentes a 1 de `a`; peso de Hamming | — |
| `mem_ones_iff` | `e ∈ ones n a ↔ ∃ i, a i = true ∧ e = n-1-i` | — |
| `pos_eq_powSum_ones`, `ones_nodup`, `ones_lt` | `pos a = powSum (ones a)`, sin repeticiones | — |
| **`popcnt_pos`** | `popcnt (pos a) = hw n a` (puente entero↔asignación) | §5 |
| `testBit_pos` | `(pos a).testBit (n-1-i) = a i` | Def. 2.1 |
| `par`, `par_succ` | `par m = m mod 2`; `par (m+1) = !par m` | — |
| `parity_eq_par_hw` | `parity a = par (hw n a)` | §5 |
| `thue`, **`thue_pos`** | `thue k = par (popcnt k)`; `thue (pos a) = parity a` | **Lema 5.1** |
| `testBit_xor_two_pow`, `add_two_pow_xor_two_pow` | `x.testBit e = false → x ⊕ 2^e = x + 2^e` y converso | — |
| `exps`, `exps_nodup`, `mem_exps`, `popcnt_eq_exps`, `exps_powSum` | `x = powSum (exps x)`; `popcnt x = |exps x|` | — |
| `popcnt_xor_two_pow_of_false/_true` | voltear un bit cambia `popcnt` en ±1 | — |
| **`thue_xor`** | `thue (x ⊕ 2^e) = !thue x` | **Lema 5.1** |
| `flipAt`, `finSum_update` | volteo de coordenada; `finSum` con un valor cambiado | — |
| `pos_flipAt_false/_true`, **`pos_flipAt`** | `pos (flipAt i a) = pos a ⊕ 2^{n-1-i}` | — |
| **`parity_flipAt`** | `parity (flipAt i a) = !parity a` (Lema 5.1 en asignaciones) | **Lema 5.1** |
| **`pos_surj`** | `k < 2^n → ∃ a, pos a = k` (biyección `pos`) | Def. 2.1 |
| `pointClause`, **`clauseFalse_pointClause`** | `C_a` de ancho `n`: `clauseFalse (pointClause a) b = true ↔ b = a` | Cor. 6.3 |
| `oddAssignments`, `parityCNF` | `O_n` y `F_n = ⋀_{a∈O_n} C_a` | §5 |
| **`falsifies_parityCNF`** | `falsifies (parityCNF n) b = parity b` (i.e. `U(F_n) = O_n`) | Cor. 6.3 |
| **`testBit_parityMask`** | `k < 2^n → (mask n (falsifies (parityCNF n))).testBit k = thue k` | **Thm 5.2(a)** |
| **`satCount_parity_succ`**, **`satCount_parity`** | `|O_{n+1}| = 2^n`; `|O_n| = 2^{n-1}` (n≥1) | §5 |
| **`popcnt_parityMask`** | `popcnt S_n = 2^{n-1}` | **Thm 5.2(b)** |

### Módulo `riveros-lean/Riveros/Cubes.lean` (217 líneas) — F2: P2.3, P2.4

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `inCube`, `inCube_eq_true` | subcubo `Q(p)` por patrón `Fin n → Option Bool` | Def. 2.2 |
| `fill`, `inCube_fill`, `eq_some_fill`, `inCube_singleton` | cubo sin coordenadas libres = un punto | — |
| `inCube_flipAt` | voltear una coordenada libre deja el cubo invariante | — |
| **`cube_not_monochromatic`** | cubo con coordenada libre: hay `a b ∈ Q(p)` con `parity a ≠ parity b` | **Lema 6.1** |
| `covers` | `U` cubre el soporte de `S` (ida y vuelta) | Def. |
| `length_le_of_nodup_subset`, `nodup_map_of_inj_on` | lemas de conteo sobre listas | — |
| **`dsop_parity_exact`** | `U.Nodup → covers U parity → U.length = 2^{n-1}` y todos los cubos son puntos | **Thm 6.2** |
| **`covertrace_parity_fragmentation`** | lo mismo para `U(F_n)` | **Cor. 6.3** |

Nota [METAFORMAL]: `dsop_parity_exact` no usa la disyunción de los cubos; basta `U.Nodup`
(la disyunción solo hace falta para que los volúmenes sumen).

---

### Módulo `riveros-lean/Riveros/MaskAlgebra.lean` (177 líneas) — P2.5(c)

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `powSum_le_two_pow_sub_one` | `l.Nodup → (∀ e ∈ l, e < m) → powSum l ≤ 2^m − 1` | acotación |
| `powSum_range` | `powSum (range m) = 2^m − 1` | lema |
| `powSum_congr_set` | dos listas sin repeticiones con el mismo conjunto de exponentes tienen la misma `powSum` | lema |
| **`mask_true`** | `mask n (fun _ => true) = 2^{2^n} − 1` | Thm 3.1(b) |
| **`mask_add_not`** | `mask n p + mask n (¬p) = 2^{2^n} − 1` | complemento |
| **`mask_not`** | `mask n (¬p) = (2^{2^n} − 1) − mask n p` | complemento |
| **`parityMask_succ`** | `S_{n+1} = S_n + 2^{2^n}·(2^{2^n} − 1 − S_n)` | **Thm 5.2(c)** |
| 5 `example` (`decide`) | `S_0 = 0, S_1 = 2, S_2 = 6, S_3 = 150`; `mask 2 true = 15`; complemento `9` | §5 |

### Módulo `riveros-lean/Riveros/CubeVolume.lean` (219 líneas) — P1.9 (volumen del subcubo)

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `freeCount` | número de coordenadas libres (`= n − k(p)`) | Def. 2.1 |
| `patHeadOK`, `inCube_consAssign_iff` | descomposición de `Q(p)` por la primera coordenada | — |
| `satCount_succ`, `satCount_and_const`, `satCount_inCube_succ` | lemas de conteo | — |
| **`satCount_inCube`** | `satCount n (inCube p) = 2^{freeCount n p}` | **Def. 2.1: `vol(p) = 2^{n−k(p)}`** |
| `clauseFalse_eq_inCube` | `clauseFalse C = inCube (clausePattern C)` | Prop. 2.5 |
| `freeCount_clausePattern` | `freeCount n (clausePattern C) = |M_C|` | Def. 2.2 |
| **`satCount_clauseFalse`** | `|Q(p(C))| = 2^{|M_C|}` | **Prop. 2.4 / Def. 2.1** |
| 4 `example` (`decide`) | `n = 3`: `|Q| = 2`, `|Q| = 1`, `|Q| = 8`; `popcnt (mask …) = 2` | §6 |

### Módulo `riveros-lean/Riveros/CubeDiff.lean` (860 líneas) — P3.1

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `fixAt`, `fixAt_self`, `fixAt_ne`, `inCube_fixAt_iff` | fijar una coordenada libre de `p` | — |
| `compatible`, `compatible_eq_true`, `compatible_iff_exists`, `compatible_false` | `Q(p) ∩ Q(r) ≠ ∅` | §3.1 |
| `cubeSubset`, `cubeSubset_eq_true`, `cubeSubset_spec` | `Q(p) ⊆ Q(r)` | §3.1 |
| `isCand`, `findFree`, `findFree_spec`, `findFree_exists`, `findFree_none` | primera coordenada fijada en `r` y libre en `p` | Alg. 1 |
| `diffCount`, `diffCount_pos`, `diffCount_fixAt` | `|supp(r) \ supp(p)|`; medida de terminación | Lema 3.2 |
| **`cubeDiff`** | Alg. 1 como recursión bien fundada (medida `diffCount`) | **Alg. 1** |
| `cubeDiff_of_not_compatible`, `cubeDiff_of_subset`, `cubeDiff_of_none`, `cubeDiff_of_some` | ecuaciones de las 4 ramas | — |
| **`cubeDiff_subset_p`** | todo cubo emitido es subcubo de `Q(p)` | — |
| **`cubeDiff_not_in_r`** | todo cubo emitido evita `Q(r)` (**incondicional**, ronda 6) | — |
| **`cubeDiff_fixes`** | las coordenadas fijadas por `p` se conservan | — |
| `compatible_fixAt` | fijar un candidato preserva la compatibilidad | — |
| **`cubeDiff_covers`** | `covers (cubeDiff p r) (Q(p) \ Q(r))` bajo compatibilidad | **Alg. 1 / Teo. 4.1** |
| **`cubeDiff_covers_all`** | igual, **incondicional** (caso incompatible: devuelve `[p]`) | **Alg. 1** |
| **`cubeDiff_pairwise_disjoint`** | cubos distintos de la familia no comparten puntos | **Teo. 4.1** |
| **`cubeDiff_nodup`** | la familia no tiene repeticiones | — |
| **`cubeDiff_length`** | `|cubeDiff p r| ≤ diffCount n p r = |supp(r) \ supp(p)|` | **Lema 3.2** |

Notas [METAFORMAL]: (a) `cubeDiff` usa la descomposición explícita indexada por los
candidatos en orden de coordenada (equivalente a la traza del Alg. 1: las llamadas
recursivas fijan `p_i := r_i`); (b) la cota necesita `compatible`: sin ella, con `n = 1`,
`p ≡ 0`, `r ≡ 1`, se tiene `|U| = 1 > 0 = diffCount`; (c) la corrección de la cobertura no
necesita hipótesis (`cubeDiff_covers_all`).

Verificación computacional reproducible: `verify/verify_cubediff.lean` (usa `#eval`; el
kernel no reduce `cubeDiff` por `decide`). Barrido exhaustivo:
cobertura + disjunción para **todos** los pares de patrones, `n = 1..4`
(9, 81, 729, 6561 pares, 0 fallos); cota para los pares compatibles
(7, 49, 343, 2401 pares, 0 fallos).

### Módulo `riveros-lean/Riveros/AddCube.lean` (609 líneas) — P3.2

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `cov`, `cov_eq_true_iff`, `cov_nil/cons/append` | `Cov(U)` como predicado booleano | Def. 2.2 |
| `volSum`, `volSum_cons/append` | `Σ_{d ∈ U} 2^{freeCount d}` | Def. 2.1 |
| `disjFam` | `U.Nodup ∧ ∀ a, |{d ∈ U : a ∈ Q(d)}| ≤ 1` | Def. 2.2 |
| `two_le_length_of_mem_ne`, `exists_pair_of_two_le` | conteo de miembros distintos | — |
| `sum_eq_length_filter_one` | si todos los términos son `≤ 1`, la suma es el número de unos | — |
| `length_filter_flatMap` | `\|filter c (flatMap f P)\| = Σ_p \|filter c (f p)\|` | — |
| `pairDisj_of_disjFam` | la disjunción da disjunción por pares | — |
| **`disjFam_append`** | disjunción de dos familias con `Cov` disjuntos | — |
| **`cov_flatMap_cubeDiff`** | `Cov(⊔_p CubeDiff(p,R)) = Cov(P) \ Q(R)` | Alg. 1 |
| `nodup_flatMap_of`, **`disjFam_flatMap`** | disjunción de un `flatMap` | — |
| `subFamily`, `cov_subFamily`, `disjFam_cubeDiff`, `disjFam_subFamily` | sustraer `Q(R)` a una familia | Alg. 2 (cuerpo) |
| `subtractAll`, `pieces` | el bucle de `AddCube` y las piezas `P` | **Alg. 2** |
| **`addCube`** | **Alg. 2 `AddCube`**: `U ++ pieces U q` | **Alg. 2** |
| **`cov_foldl_subFamily`**, **`cov_pieces`** | `Cov(P) = Q(q) \ Cov(U)` | **Teo. 4.1** |
| `disjFam_foldl_subFamily`, **`disjFam_pieces`** | las piezas son disjuntas | **Teo. 4.1** |
| **`cov_addCube`** | `Cov(U ∪ P) = Cov(U) ∪ Q(q)` | **Teo. 4.1** |
| **`disjFam_addCube`** | `AddCube` preserva la disjunción | **Teo. 4.1 / Alg. 2** |
| `stepFam`, `trace` | COVERTRACE sobre la CNF `F` (Alg. 3) | **Alg. 3** |
| `cov_foldl_stepFam`, **`cov_trace`** | `Cov(U_trace) = U(F)`, i.e. `cov a = falsifies F a` | **Teo. 4.1** |
| `disjFam_foldl_stepFam`, **`disjFam_trace`** | `U_trace` es disjunta | **Teo. 4.1** |
| `length_filter_or`, **`satCount_or_disjoint`** | `#` de una disyunción disjunta es la suma | — |
| `disjFam_cons_tail`, `disjFam_cons_cov` | consecuencias de la disjunción | — |
| **`satCount_cov`** | aditividad: `\|Cov(U)\| = volSum U` (familia disjunta) | **Lema 2.1** |
| `satCount_not_cov` | `#(¬Cov(U)) = 2^n − volSum U` | — |
| **`satCount_eq_sub_volSum`** | `#SAT(F) = 2^n − volSum (trace F)` | **Teo. 4.1 (conteo exacto)** |
| **`popcnt_mask_eq_volSum`** | `popcnt S(F) = volSum (trace F)` | Teo. 3.1(d) + 4.1 |

Notas [METAFORMAL]: (a) `trace` usa `List.foldl` sobre las cláusulas, de modo que el
invariante es literalmente el prefijo `U_t` de Alg. 3 (las leyes `cov_foldl_stepFam` y
`disjFam_foldl_stepFam` son para `foldl` empezando en cualquier `U₀` disjunta);
(b) `AddCube` se define con el bucle `subtractAll` sobre `U` y las piezas `[q]` iniciales,
lo que reproduce Alg. 2 (incluido el caso `P = ∅`, donde el `foldl` devuelve `[]`);
(c) la disjunción se codifica como cota de cardinal filtrado
(`∀ a, |{d ∈ U : a ∈ Q(d)}| ≤ 1`) más `Nodup`, que es lo que necesita la aditividad del
volumen.

### Módulo `riveros-lean/Riveros/Witness.lean` (612 líneas) — P3.3

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `Pat`, `emptyPat`, `covCount` | `c(ρ) = |Cov(U) ∩ Q(ρ)|` | Prop. 4.2 |
| `covCount_le_pow` | `c(ρ) ≤ 2^{freeCount ρ}` | — |
| `freeCount_pos`, `freeCount_fixAt` | coordenada libre ⇒ `freeCount ≥ 1`; fijarla baja en 1 | — |
| `inCube_fixAt_or`, **`covCount_split`** | `c(ρ) = c(ρ[xi=0]) + c(ρ[xi=1])` (partición) | **Prop. 4.2** |
| `gstep`, **`gstep_spec`**, **`gstep_fixes`**, `gstep_preserves` | el paso voraz preserva `c(ρ) < 2^{freeCount ρ}` y fija su coordenada | Prop. 4.2 |
| `greedy`, `greedyFix`, `witness`, **`greedy_spec`** | el voraz completo (invariante + todas las coordenadas fijadas) | Prop. 4.2 |
| `freeCount_eq_zero`, `satCount_eq_zero_iff`, `covCount_emptyPat` | lemas de cierre | — |
| **`witness_not_cov`** | `|Cov(U)| < 2^n ⇒ cov n U (witness n U) = false` | **Prop. 4.2 (corrección)** |
| **`witness_not_cov_disj`** | para familias disjuntas basta `volSum n U < 2^n` | Prop. 4.2 |
| **`trace_witness_sat`**, **`satisfiable_iff_volSum_lt`** | salida SAT de Alg. 3; criterio SAT | Alg. 3 |
| **`covCount_sum`** | `c(ρ) = Σ_{u ∈ U} satCount (inCube u && inCube ρ)` (suma de `|U|` términos) | Prop. 4.2 (`O(|U|)`) |
| `witnessWork`, **`witnessWork_le`** | coste del voraz `= n·|U|` evaluaciones de término | Prop. 4.2 (`O(n·|U|)`) |
| `workT`, **`foldl_stepFam_length`**, **`trace_length_eq_workT`** | `|U_F| = |U_0| + T` (contabilidad de la fragmentación) | **Def. 5.1 / Prop. 5.2** |
| `foldl_stepFam_length_mono` | `|U_t| ≥ |U_{t-1}|` (solo se añaden cubos) ⇒ `S ≤ T` | Prop. 5.2 |
| `cubeSubset_self`, `compatible_self`, `cubeDiff_self`, `pieces_nil`, `pieces_self`, `stepFam_nil`, `stepFam_self` | cláusulas idénticas: `cubeDiff q q = []` | — |
| **`workT_replicate`**, **`trace_replicate_singleton`** | con `m+1` cláusulas idénticas, `T = 1` y la familia final es un solo cubo | Prop. 5.2 (`+m` necesario) |

### Módulo `riveros-lean/Riveros/Dsop.lean` (306 líneas) — P3.4

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `termSat`, `isDsop` | DSOP = cobertura + `Nodup` + disjunción por pares | Def. 7.1 |
| `disjFam_of_isDsop` | una DSOP es una familia disjunta | — |
| **`falsifies_eq_terms`**, `falsifies_eq_terms_fun` | `¬F ≡ ⋁_{C∈F} T(p(C))` | **Prop. 7.2** |
| **`trace_isDsop`** | `trace n F` es una DSOP para `falsifies F` | **Teo. 7.3** |
| **`isDsop_satCount`**, `trace_satCount`, `trace_model_count` | CT: `#g = volSum U`; `#SAT(F) = 2^n − volSum` | §7.2 |
| `trace_satisfiable_iff`, **`trace_witness`** | SAT: criterio `volSum < 2^n` y testigo voraz | §7.2 |
| **`isDsop_entails_iff`** | CE: `g ⊨ C` sii ningún cubo de `U` es compatible con `p(C)` (`O(\|U\|)` chequeos) | §7.2 |
| `sliceAt`, `sliceFam`, `inCube_consAssign_slice`, `cov_sliceFam` | rebanado (condicionar la primera variable) | — |
| `nodup_filterMap_some`, **`isDsop_slice`** | CD: el rebanado de una DSOP es DSOP de la función condicionada | §7.2 |

Nota [METAFORMAL]: (a) el voraz recorre `List.finRange n` en orden; el invariante es
`covCount n U ρ < 2^{freeCount n ρ}` y la partición `covCount_split` da la mitad estricta;
(b) el coste se mide en «términos evaluados» (`witnessWork`), con `covCount_sum`
justificando que cada conteo es `|U|` términos; el coste `O(1)` por término con bitmasks
depende de la representación y no se formaliza; (c) la contabilidad de Prop. 5.2 se
formaliza como identidad exacta (`|U_F| = |U_0| + T`) y el caso de las `m+1` cláusulas
idénticas muestra por qué el término `+m` es necesario; el `O((T+m)·c(n))` es una lectura
en modelo de coste (no formalizada como tal).

### Módulo `riveros-lean/Riveros/CubeInter.lean` (168 líneas) — contribución por término (Prop. 4.2)

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `interPat` | meet de patrones: fija lo que `p` fija, si no lo de `r` | — |
| **`freeCount_eq_inter_add_diffCount`** | `freeCount (interPat u ρ) + diffCount n u ρ = freeCount u` (i.e. `(n−k−t)+t = n−k`) | Prop. 4.2 |
| **`inCube_interPat`** | con `compatible p r`: `Q(interPat p r) = Q(p) ∩ Q(r)` | — |
| **`satCount_inter`** | `\|Q(p) ∩ Q(r)\| = if compatible then 2^{freeCount (interPat)} else 0` | — |
| **`covCount_term`** | `\|Q(u) ∩ Q(ρ)\| = if compatible u ρ then 2^{freeCount u − diffCount u ρ} else 0` | **Prop. 4.2** |
| **`covCount_sum_inter`** | `c(ρ) = Σ_{u ∈ U} (if compatible u ρ then 2^{n−k(u)−t} else 0)` | **Prop. 4.2** |

### Módulo `riveros-lean/Riveros/Query.lean` (145 líneas) — consultas puntuales (P4.6)

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `assignOf n k` | asignación de posición `k` (bits de `k`) | §3 |
| `mem_ones_assignOf`, **`pos_assignOf`**, `assignOf_inj` | `pos (assignOf n k) = k` para `k < 2^n` (inversa de `pos`) | — |
| **`bit_query`** | `(mask n (falsifies F)).testBit k = falsifies F (assignOf n k)` | **Prop. 3.1** |
| `falsifies_any_clause` | `falsifies` es un `any` sobre las `m` cláusulas (coste `O(m)`) | Prop. 3.1 |
| **`bit_query_cov`** | variante DSOP: el bit es `cov n (trace n F) (assignOf n k)` (`\|U\|` tests de cubo) | Prop. 3.3 |
| `inCube_allFin` | `inCube p a` es un `allFin` sobre las `n` coordenadas | Prop. 3.3 |
| `testBit_div_two_pow'`, **`assignOf_block`** | bloque alineado `[k, k+2^r)`: `assignOf n (k+j)` y `assignOf n k` coinciden en las `n−r` primeras coordenadas | **Prop. 3.3** |
| **`assignOf_block_ne`**, `bit_block` | las `2^r` asignaciones del bloque son distintas; cada bit es una evaluación de `F` | Prop. 3.3 |

### Módulo `riveros-lean/Riveros/Dfcnf.lean` (302 líneas) — cláusula ancha y dualidad (P4.2, P4.6)

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `cubeClause` | cláusula de un patrón (dual de `clausePattern`) | Def. 7.1 / Teo. 4.3 |
| **`clausePattern_cubeClause`**, **`cubeClause_clausePattern`** | adjunción: `p(C_u) = u`, `C_{p(C)} = C` | Teo. 4.3 |
| **`clauseFalse_cubeClause`** | `clauseFalse (cubeClause u) = inCube u` | Teo. 4.3 |
| **`falsifies_map_cubeClause`**, `falsifies_map_clausePattern` | `falsifies (U.map cubeClause) = cov U`; `falsifies G = cov (G.map clausePattern)` | Teo. 4.3 |
| `isDfcnf`, `chiDsop`, `chiDfcnf` | DF-CNF (cubos disjuntos), `χ⊔`, mínimo sobre DF-CNFs | Teo. 4.3 |
| `disjFam_of_pairwise` | disjunción por pares ⇒ `disjFam` | — |
| **`cover_to_dfcnf`** | de una cobertura disjunta `U` a la DF-CNF `U.map cubeClause` (mismo tamaño, equivalente) | **Teo. 4.3 (ida)** |
| **`dfcnf_to_cover`** | de una DF-CNF equivalente a la cobertura disjunta `G.map clausePattern` | **Teo. 4.3 (vuelta)** |
| **`chiDsop_iff_chiDfcnf`** | `χ⊔(g) ≤ K ↔ ∃` DF-CNF con `K` cláusulas (⇒ igualdad de mínimos) | **Teo. 4.3** |
| `powSum_flatMap`, **`mask_eq_sum_of_cover`** | `S(F) = Σ_{u∈U} S_{C_u}` como **suma aritmética** (sin acarreos) | **Cor. 4.4** |
| **`clause_isDsop`**, **`chiDsop_clause_one`** | `U(C) = Q(p(C))` es un solo cubo: `χ⊔(U(C)) = 1` | **Teo. 3.3 (P4.2)** |
| **`clause_satCount`** | `#SAT(C) = 2^n − 2^{|M_C|}` | Teo. 3.3 |

Nota [METAFORMAL]: (a) `chiDsop`/`chiDfcnf` se enuncian como existencias para cada `K`;
la igualdad de mínimos `χ⊔(g) = min{K : …}` se sigue de `chiDsop_iff_chiDfcnf` (no se
introduce `Nat.find`); (b) el acarreo cero se prueba por conjuntos de exponentes
(`powSum_congr_set` + `nodup_flatMap_of`), sin pasar por bits; (c) la parte «A = 1»
(subespacio afín) del Teo. 3.3 es P4.3 y sigue pendiente; (d) la Prop. 3.3 se formaliza
como alineación de bloque (`assignOf_block`), no como contabilidad de operaciones.

### Módulo `riveros-lean/Riveros/Walsh.lean` (731 líneas) — P8.1

Transformada de Walsh–Hadamard sobre `Int` (sin ℝ ni ℚ):

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `dot` | producto escalar en `{0,1}^n` módulo 2 (recursivo) | — |
| `dot_zero_left`, `dot_xor_left`, `dot_xor_right`, `dot_comm` | linealidad y conmutatividad del producto escalar | — |
| `sign α x` | `χ_α(x) = (-1)^{α·x}` como `Int` (±1) | — |
| `sign_mul`, `sign_sq`, `sign_mul_right`, `sign_comm`, `sign_consAssign` | leyes del carácter | — |
| `unitVec`, `dot_unitVec`, `flipAt_eq_xor`, `dot_flipAt`, `sign_flipAt` | voltear una coordenada con `α i = true` niega el carácter | Lema 5.1 |
| `sumAll` | `Σ` sobre `Assignment n` (recursivo, sin Mathlib) | — |
| `sumAll_congr/zero/add/mul_left/mul_right/neg/const` | leyes de la suma | — |
| `zeroA`, `isZeroA`, `isZeroA_iff`, `isZeroA_xor`, `isZeroA_consAssign*` | predicado booleano «`α = 0`» (evita `Decidable` sobre funciones) | — |
| **`sumAll_sign_zero`** | `Σ_x χ_α(x) = 2^n` si `α = 0` y `0` si no | **ortogonalidad** |
| **`orthogonality`** | `Σ_x χ_α(x) χ_β(x) = if α = β then 2^n else 0` | **ortogonalidad** |
| `sumAll_swap` | intercambio de las dos sumas | — |
| **`sumAll_single`**, `sumAll_delta_mul` | `Σ_y (if y = x then c else 0) = c` (delta de Kronecker) | — |
| **`walsh`** | `f̂(α) = Σ_x χ_α(x) f(x)` | **§6 Parte II** |
| **`walsh_inversion`** | `Σ_α f̂(α) χ_α(x) = 2^n f(x)` (inversión sin divisiones) | §6 |
| **`parseval`** | `Σ_α f̂(α) ĝ(α) = 2^n Σ_x f(x) g(x)` (forma polarizada) | §6 |
| `sumAll_mul_sumAll` | producto de sumas como suma de productos | — |
| `flipAt_flipAt`, `inCube_flipAt_iff`, `sumAll_flipAt` | involución, cubos invariantes en coordenadas libres, reindexación | — |
| `cubeInd` | indicador de un cubo en `Int` | — |
| **`walsh_cubeInd_vanishes`** | si `p i = none` y `α i = true`, `f̂(α) = 0` | **P4.1(c)** |

Nota [METAFORMAL]: (a) se evita ℝ; los enunciados son identidades enteras, de modo que el
paso a ℚ o ℝ es un `Nat.cast`/inmersión y no requiere rehacer las pruebas;
(b) `if isZeroA α then … else …` usa un predicado booleano porque en el núcleo no hay
`DecidableEq` para funciones `Fin n → Bool` (la igualdad de asignaciones es indecidible sin
`Fintype`/`Classical`); (c) `walsh_cubeInd_vanishes` fue la mitad de Prop. 3.1(c); la otra
mitad (conteo `≤ 2^{k(p)}` de coeficientes no nulos y cota de unión `s(F) ≤ Σ_j 2^{|P_j|}`)
se cerró en la ronda 18 en `FourierSparsity.lean` (`walsh_cubeInd_eq`,
`fourierSparsity_le_of_disjFam`).

### Módulo `riveros-lean/Riveros/Hess.lean` (539 líneas) — P9.1 (y parte de P9.2)

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `litCount` | ancho de la cláusula: número de literales presentes | §2 |
| `litTrue C x` | vector de valores de verdad de los literales (`false` en ausentes) | §2 |
| `subSupport`, `subSupport_eq_true` | `α` soportada en `C`: `α i = false` si `C i = none` | Def. de `E(C)` |
| `subSum n C f` | `Σ_{α ⊆ supp C} f α` (recursivo; cada subconjunto una vez) | Def. de `E(C)` |
| `subSum_congr`, `subSum_add`, `subSum_neg` | linealidad de la suma sobre subconjuntos | — |
| **`subSum_const`** | `Σ_{α ⊆ supp C} 1 = 2^{litCount C}` | — |
| `isZeroA_litTrue` | `isZeroA (litTrue C x) = clauseFalse C x` | — |
| `litCount_zero_iff`, `subSupport_isZeroA`, `litCount_pos_of_not_isZeroA` | ancho `0` ⇔ cláusula vacía | — |
| **`subSum_parity`** | `Σ_{α ⊆ supp C} [α·y = 1] = 2^{w−1}` si `y ≠ 0`, y `0` si no | **`prop:parity`** |
| **`clause_identity`** | `2^{K−w} · Σ_{α ⊆ supp C} [α·y = 1] = 2^{K−1} · [C satisfecha]` | **`cor:weighted` + `lem:clause`** |
| `satNum`, `hessScore` | `sat_φ(x)` y `score_{E(φ)}(x)` como enteros | §2 |
| **`hess_identity`** | `score_{E(φ)}(x) = 2^{K−1} · sat_φ(x)` para ancho máximo `K` | **`thm:identity`** |
| `eqCount`, `occCount` | `\|E(φ)\| = Σ_C (2^{\|C\|}−1)`; ocurrencias `Σ_C \|C\|(2^{\|C\|}−1)` | `prop:size` |
| **`eqCount_le_seven`**, **`occCount_le`** | en 3-CNF: `\|E(φ)\| ≤ 7m` y ocurrencias `≤ 21m` | **`prop:size`** |

Nota [METAFORMAL]: (a) los subconjuntos de literales se codifican como asignaciones `α`
soportadas en `C`; `subSum` los enumera por recursión sobre `n` (el subconjunto vacío
`α = 0` está incluido y aporta `0` a la suma de paridad, de modo que equivale a sumar
sobre `S ≠ ∅`); (b) `[·]` es el indicador entero; (c) `prop:parity` se prueba por
inducción sobre `n` con la recurrencia `P(α_0=0) + P(α_0=1)` y, en el caso
`y_0 = 1`, la identidad `Σ[dot = 0] = 2^{w'} − Σ[dot = 1]`; (d) el peso
`ω_w = 2^{K−w}` se multiplica fuera de la suma, como en el artículo.

### Módulo `riveros-lean/Riveros/Contain.lean` (261 líneas) — P4.5 (parte sin modelo)

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `cubeInU F R` | `Q(R) ⊆ U(F)`: todo punto del cubo falsifica `F` | Teo. 7.3 |
| `cubeInUCheck`, **`cubeInUCheck_iff`** | decisión por enumeración de las `2^n` asignaciones | — |
| **`not_cubeInU_iff`** | `¬ (Q(R) ⊆ U(F)) ↔ ∃ a ∈ Q(R), falsifies F a = false` (testigo de fallo) | «en coNP» |
| `inCube_emptyPat`, `Unsat`, `unsat_iff` | cubo total; insatisfacibilidad | — |
| **`containment_total_iff_unsat`** | `Q(all) ⊆ U(G) ⟺ G` insatisfacible (ingrediente de dureza) | **Teo. 7.3** |
| `covCovers F D` | `U(F) ⊆ Cov(D)` | Cor. 7.4 |
| **`covers_iff_covCovers_and_contain`** | `Cov(D) = U(F) ⟺` cobertura `∧ ∀ d ∈ D, Q(d) ⊆ U(F)` | **Cor. 7.4 / Obs. 7.2** |
| **`covCovers_iff_witness`** | cobertura `⟺ ¬∃ a, falsifies F a = true ∧ cov D a = false` (consulta `¬F ∧ ¬Cov`) | **Obs. 7.2** |
| **`wrong_query_refutes`** | la consulta equivocada `F ∧ ¬Cov(D)` sí tiene modelos con `D` cubriendo `U(F)` | Obs. 7.2 |
| `contained_of_cubeSubset` | chequeo suficiente: `Q(R) ⊆ Q(d)` con `d ∈ D` | — |
| `nodup_of_filter_le_one` | el chequeo `≤ 1` por punto implica `Nodup` (evita `DecidableEq`) | — |
| **`verifyDsop`**, **`verifyDsop_sound`**, **`verifyDsop_complete`** | verificador por enumeración: acepta **⟺** `D` es DSOP de `U(F)` | Cor. 7.4 |

Nota [METAFORMAL]: la clasificación «coNP-completo» (Teo. 7.3, Cor. 7.4) **no** se
formalizaba aquí porque exige un modelo de computación. Desde la ronda 12 ese modelo
existe (`Complexity.lean`, fase F14), así que la clasificación es ya enunciable (ver P14.5).

### Módulo `riveros-lean/Riveros/Complexity.lean` (460 líneas) — F14: modelo de computación

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `St`, `initSt` | estado: `input`, `read` (cursor), `aux`, `out`; estado inicial | P14.1 |
| `Op` (15 constructores), `execOp` | operaciones elementales finitas, coste 1 | P14.1 |
| `Cond`, `Cond.eval` | condiciones (`outIs`, `readLt`, `auxEmpty`) | P14.1 |
| **`Bound`**, `Bound.val` | cotas de `repN` restringidas a longitudes (`inputLen`, `auxLen`, `readPos`) — ronda 13 | P14.1 |
| `Prog` (`act/seq/ift/rep/repN`), `iter`, `iterCost`, `Prog.run`, `Prog.cost` | sintaxis, semántica y coste (recursión estructural) | P14.1 |
| `iter_comm`, `iter_succ` | leyes de la iteración | — |
| **`iterCost_le`** | `n` iteraciones con coste `≤ d` cuestan `≤ n·d` | — |
| `Monotone`, `Monotone.add_const`, `monotone_le` | cotas monótonas (para encadenar) | — |
| `DecidesInTime`, `InP`, `InNP`, `InCoNP` | las clases | P14.2 |
| `IsPolyComputable` (con cota de longitud de salida), `PolyReduces`, `NPHard`, `InNPComplete` | reducciones y completez | P14.2 |
| **`InP_subset_InNP`** | `P ⊆ NP` | P14.2 |
| **`InP_subset_InCoNP`** | `P ⊆ coNP` | P14.2 |
| `containsTrue`, `orState`, `orState_succ/_input/_read/_out` | programa con `repN` que recorre la entrada | — |
| **`containsTrue_decides`**, **`containsTrue_inP`**, **`containsTrue_inNP`** | «existe un bit 1 en la entrada» está en `P` (y en `NP`) en tiempo `n` | P14.2 |
| `prepProg`, `prepProg_run`, `prepProg_cost` | programa de paso: lleva `s.aux = y` a `initSt y []` (coste 4) | P14.3 |
| **`isPolyComputable_id`**, **`isPolyComputable_nil`**, **`isPolyComputable_comp`** | identidad, constante y **composición** de funciones polinómicamente computables | P14.3 |
| **`polyReduces_refl`**, **`polyReduces_trans`** | la reducción polinómica es preorden | P14.3 |
| **`NPHard_of_polyReduces`** | `NPHard A → PolyReduces A B → NPHard B` | P14.3 |

Nota [METAFORMAL]: el modelo es una **máquina de pila con coste unitario** (operaciones
elementales finitas, `seq`, `ift`, `rep`, `repN`), no una máquina de Turing literal: el
coste es una recursión estructural sobre el programa, lo que permite demostrar cotas de
tiempo sin simular paso a paso. Las operaciones son un conjunto cerrado (ninguna
operación arbitraria) y **`repN` sólo admite cotas de longitud** (`Bound`), de modo que
las cotas no son vacuas; `containsTrue_decides` es un ejemplo no trivial que lo verifica.
Los enunciados de clase (P, NP, coNP, reducciones) son independientes del modelo concreto.

### Módulo `riveros-lean/Riveros/Encoding.lean` (251 líneas) — P14.3: codificación `CNF n ↔ Word`

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `bitOfSign`, `decSym` | 2 bits por variable: `ff` ausente, `tf` positivo, `ft` negativo | P14.3 |
| `encClause` | codificación de una cláusula: `2n` bits, variables en orden creciente | P14.3 |
| `decClauseR` | decodifica una cláusula y devuelve el resto de la palabra | P14.3 |
| **`decClauseR_enc`** | `decClauseR n (encClause n C ++ rest) = some (C, rest)` | P14.3 |
| **`encClause_length`** | `(encClause n C).length = 2n` | P14.3 |
| `encCNF`, `encCNF_cons`, `encCNF_nil` | codificación de una CNF (concatenación) | P14.3 |
| `decClausesSucc` | decodifica una lista de cláusulas con «fuel» | P14.3 |
| **`decClausesSucc_enc`** | con `fuel > |F|`: `decClausesSucc m fuel (encCNF (m+1) F) = some F` | P14.3 |
| **`decCNF_enc_succ`**, **`encCNF_inj_succ`** | la codificación se recupera por decodificación y es **inyectiva** | P14.3 |
| **`satLang`**, `unsatLang` | lenguaje de satisfacibilidad sobre `Word`; su complemento | P14.3 |
| `satLang_of_sat` | modelo de `F` ⇒ `encCNF F ∈ satLang` | P14.3 |

Nota [METAFORMAL]: la codificación es un prefijo libre: la aridad no va en la palabra
(la longitud de cada cláusula es `2n`, así que un mismo `Word` puede admitir lecturas con
distinta aridad); para las reducciones eso es inocuo, y para `InNP` el verificador recibe
la aridad en el testigo. Se deja como está y se documenta.

---

### Módulo `riveros-lean/Riveros/SatVerifier.lean` (1260 líneas) — `SAT ∈ NP` (rondas 14–17)

Verificador de asignaciones: fase A (aridad por cabecera unaria) y fase B (bucle por
cláusulas), con máquina de pila + testigo (`wit`, `wread`) + banderas (`out`, `flag`,
`acc`).

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `noop`, `headerBody`, `headerPhase` | fase A: lee la cabecera unaria y deja `aux = replicate (m+1) true` | P14.1 |
| **`headerPhase_spec`** | tras la fase A: `out = true`, `read = m+2`, `aux = replicate (m+1) true`, `input`/`wit` intactos | P14.1 |
| `varPresent`, `varBody`, `clauseStep`, `bodyB`, `phaseB`, `satVerifier` | fase B: por cada cláusula (2n bits) reinicia el testigo, evalúa literales y acumula en `acc` | P14.2 |
| **`varBody_absent/present/read/cost_*`** | un paso por variable: consume **siempre 2 bits**, `acc := acc \|\| (signo ^^ bit del testigo)` | P14.2 |
| **`encClause_getD`** | bit `2i` = presencia del literal `i`, bit `2i+1` = su signo | P14.2 |
| **`clauseFalse_eq_not_anyLt`** | `clauseFalse C a = !(anyLt C a n)` (OR de verdades de literales) | P14.2 |
| **`varLoop_acc`** | tras el bucle de variables: `acc = !clauseFalse C a`, `read = |pre|+2n`, `wread = n` | P14.2 |
| **`clauseStep_spec`** | tras una cláusula: `out := out && !clauseFalse C a`, `read += 2n` | P14.2 |
| **`phaseB_iter`** | tras `F`: `out := out && !falsifies F a`, `read := |pre| + 2n·|F|` | P14.2 |
| **`satVerifier_out`** | `(run satVerifier (initSt (encInst m F) w)).out = !falsifies F (bits de w)` | P14.2 |
| **`satVerifier_inst`**, **`satVerifier_inst_sat`** | el verificador acepta `encInst m F` con testigo `w` ⟺ `F` satisfacible con los bits de `w`; ⟺ `F` satisfacible | **P14.3** |
| **`satVerifier_cost_le`** | coste ≤ `8|x|² + 10|x|` (independiente del testigo) | P14.3 |
| **`satCostBound`**, `satCostBound_mono` | cota monótona `8n² + 10n + 9` | P14.3 |
| **`verLang`**, **`verLang_inNP`** | `verLang x := ∃ w, out = true ∧ |w| ≤ satCostBound |x|`; **`InNP verLang`** | **`SAT ∈ NP`** |

Nota [METAFORMAL]: (a) el lenguaje `verLang` se define por el verificador (es la forma
estándar: `L ∈ NP` sii hay verificador polinómico), y `satVerifier_inst_sat` lo conecta
con la satisfacibilidad de `F` sobre codificaciones; (b) la cota de coste es uniforme en
el testigo porque el programa sólo lee `wit[wread]` con `wread < n ≤ |input|`; (c) la
fase A consume la cabecera y deja `read = m+2`, de donde la fase B arranca con
`pre = header (m+1)`.

---

### Módulo `riveros-lean/Riveros/FourierSparsity.lean` (673 líneas) — P4.1(c) y Teo. 3.3 (ronda 18)

Dispersión de Fourier: `s(f) = #{α : f̂(α) ≠ 0}` con `f̂ = walsh n f` (`Int`), el soporte
de un patrón `p` tiene `fixedCount n p = k(p)` coordenadas y `suppIn p α` dice que `α`
vale `false` en las coordenadas libres de `p` (es decir `supp(α) ⊆ supp(p)`).

| Declaración Lean | Enunciado | Fuente |
|---|---|---|
| `fixedCount`, `freeCount_add_fixedCount` | `k(p)` (coordenadas fijadas) y `freeCount p + fixedCount p = n` | Def. 2.1 |
| `suppIn`, `suppIn_eq_true`, `suppIn_succ`, `fill_consAssign` | `α` soportada en `supp(p)`; descomposición por la primera coordenada | Def. 2.2 |
| `sign_consAssign_mul` | `χ_α(consAssign b a) = (if α 0 && b then −1 else 1) · χ_{α'}(a)` | — |
| `walsh_cubeInd_cons`, `two_pow_one_add` | contribución de la primera coordenada a `walsh (cubeInd p)` | — |
| **`walsh_cubeInd_eq`** | **espectro exacto de un cubo**: `walsh (cubeInd p) α = sign α (fill p) · 2^{freeCount p}` si `suppIn p α`, y `0` si no | **Teo. 3.3** |
| `fourierSuppCoord`, `fourierSparsity` | `s(f) = |(allAssignments n).filter (f̂(α) ≠ 0)|` | Prop. 3.1(c) |
| `sign_ne_zero`, **`walsh_cubeInd_ne_zero_iff`** | `f̂(α) ≠ 0 ⟺ α` soportada en el soporte del cubo | Prop. 3.1(c) |
| `dualPat`, `inCube_dualPat`, `freeCount_dualPat`, **`satCount_suppIn`** | `#{α : suppIn p α} = 2^{fixedCount p}` | — |
| **`fourierSparsity_cubeInd`** | **`s(cubeInd p) = 2^{k(p)}`** (exactamente) | **Teo. 3.3** |
| `walsh_add`, `walsh_zero`, `mul_list_sum`, `sumAll_list_sum`, `walsh_list_sum` | linealidad de la transformada sobre sumas finitas | — |
| **`cubeInd_sum_eq_cov`** | familia disjunta: `Σ_{p∈U} 1_{Q(p)} = [Cov(U)]` (indicador entero) | — |
| **`walsh_famInd`** | `walsh (Σ_{p∈U} cubeInd p) α = Σ_{p∈U} walsh (cubeInd p) α` | — |
| `filter_length_le_of_imp`, `filter_or_length_le`, `exists_ne_zero_of_sum_ne_zero`, `suppCoord_sum_le`, `anySupp_filter_le` | cota de unión: el soporte de una suma está en la unión de los soportes | — |
| **`fourierSparsity_le_of_disjFam`** | **Prop. 3.1(c)**: `disjFam U ⟹ s(⋁_{p∈U} Q(p)) ≤ Σ_{p∈U} 2^{k(p)}` | **Prop. 3.1(c)** |
| **`fourierSparsity_isDsop`** | lo mismo para una DSOP `g` (`isDsop n U g`) | Prop. 3.1(c) |
| **`fourierSparsity_trace_le`** | cota para la región prohibida de una CNF vía la DSOP de COVERTRACE | Prop. 3.1(c) |
| `fixedCount_clausePattern`, **`fourierSparsity_clauseInd`** | `k(p(C)) = litCount C`; `s(1_{U(C)}) = 2^{litCount C}` | **Teo. 3.3** |
| 4 `example` (`decide`) | `n = 2`: cubo de ancho 1 ⟹ `s = 2`; cubo total ⟹ `s = 1`; cláusula de ancho 3 ⟹ `s = 8`; `(x₁ ∨ ¬x₂)` con `x₃` ausente ⟹ `s = 4` | Teo. 3.3 |

Nota [METAFORMAL]: (a) `s(F)` se formaliza sobre el indicador `Int`-valuado de la unión
(`fun x => if cov U x then 1 else 0`), que es la función representada por la DSOP; (b) la
cota de unión se prueba por listas (`filter_or_length_le` + `filter_length_le_of_imp`), sin
`Finset` ni cardinales de conjuntos; (c) el paso «exactamente `2^k`» del Teo. 3.3 usa
`satCount_suppIn` (conteo por el patrón dual) y que todo coeficiente soportado es
`±2^{freeCount} ≠ 0`; (d) `fourierSparsity_le_of_disjFam` no necesita la hipótesis
`disjFam` (su enunciado es sobre la **suma** de indicadores de cubos); la lectura como
unión —y la DSOP— entra por `cubeInd_sum_eq_cov` en `fourierSparsity_isDsop`. El ítem (a)
de Prop. 3.1 (subespacios afines) y el (b) (ZDD) siguen pendientes.

### Módulo `riveros-lean/Riveros/Affine.lean` (995 líneas) - P4.3 parcial y P4.1(a) (ronda 19)

**Teo. 3.4 (subespacio afín y Fourier)** para sistemas de filas linealmente independientes
(hipótesis `RowsIndep r`: la aplicación `s ↦ sumRows r s`, sobre `s : Fin k → Bool`, es
inyectiva). Si `H = {x : ∀ j, dot (r j) x = b j}` y las filas son independientes:

- `|H| = 2^{n−k}` (`linSys_satCount`) y `k ≤ n` (`rowsIndep_k_le_n`);
- el soporte de Fourier de `1_H` es exactamente el espacio de filas `{sumRows r s}`
  (`linSys_walsh_ne_zero_iff`), con `f̂(sumRows r s) = ±2^{n−k}` (`linSys_walsh_mul_value`);
- `s(1_H) = 2^k` (`fourierSparsity_linSys`); con `n = d + k`, `s(1_H) = 2^{n−d}`
  (**`affine_teo34`**, el enunciado del Teo. 3.4).

Prueba en cinco pasos:

1. **Identidad local**: `1 + ε c · χ_r(x) = 2 · [r·x = c]` (`one_add_eps_sign`), y por producto
   `2^k · [linSys r b](x) = Π_j (1 + ε_j χ_{r_j}(x))` (`ind_mul_prodFin`).
2. **Expansión**: `Π_j (1 + a_j) = Σ_s Π_j (if s_j then a_j else 1)` (`sumAll_prodFin`); con
   `sign_sumRows` (`χ_{sumRows r s} = Π_j [s_j] χ_{r_j}`) y `termFactor` se obtiene
   **`walsh_ind_mul`**: `2^k · f̂(α) = Σ_s [α = sumRows r s] · ε_s · 2^n`.
3. **Ortogonalidad** (`orthogonality`) + **Fubini** (`sumAll_fubini`): la suma colapsa a los `s`
   con `sumRows r s = α`, y con `RowsIndep` hay a lo sumo uno.
4. **Recuento**: `2^k · |H| = 2^n` en `Int` (`linSys_two_pow_mul_satCount`), cancelación en `Nat`.
5. **Soporte**: `inRows` (pertenencia booleana al espacio de filas), `linSys_walsh_ne_zero_iff`;
   el recuento del soporte es el del `map sumRows (allAssignments k)` (nodup por inyección).

**P4.1(a)**: `LinEq`/`linSat` (sistemas por lista de ecuaciones), `IsAffineSet`, `cubeSys` +
`cubeSys_linSat` (`linSat (cubeSys p) x = inCube p x`: **todo cubo es un sistema afín**),
`cube_isAffineSet`, `AdsopPieces`, `adsopPieces_one` (Teo. 3.4: pieza única) y
**`adsopPieces_of_isDsop`** (Prop. 3.1(a): una DSOP de `K` cubos da una cubierta afín de `K`
piezas, `A(F) ≤ K(F)`).

**Ejemplos**: `parity_teo34` (`|O_n| = 2^{n−1}`, `s = 2`; coincide con `satCount_parity`);
4 `example` por `decide` (paridad `n = 3`: `|H| = 4`, `s = 2`; sistema de dos filas en `n = 3`:
`|H| = 2`, `s = 4`).

**Límite declarado**: el caso general (filas dependientes) exige rango–nulidad sobre `𝔽₂`
(`dim ker + rango = n`) y no se formaliza en esta ronda; ningún otro teorema del corpus lo usa.

## 6. Ruta crítica inmediata (siguiente orden de trabajo)

1. ~~P1.6–P1.11~~ **LISTO**; ~~P2.1–P2.5~~ **LISTO**; ~~P1.9 (volumen)~~ **LISTO**;
   ~~P3.1 (`CubeDiff` + cota)~~ **LISTO** (ronda 5); ~~P3.2 (`AddCube` + Teo. 4.1)~~
   **LISTO** (ronda 6); ~~P3.3 (testigo + coste)~~ y ~~P3.4 (DSOP)~~ **LISTO** (ronda 7);
   ~~P4.2 (cláusula ancha)~~ y ~~P4.6 (consultas)~~ **LISTO** (ronda 8);
   ~~P8.1 (Walsh–Hadamard)~~ **LISTO** sobre ℤ (ronda 9); ~~P9.1 (identidad de Fourier de
   una cláusula + teorema global)~~ **LISTO** (ronda 10); ~~P9.2 (umbral `B`, `U`,
   `cor:objective`)~~ **LISTO** y ~~P4.5 (parte sin modelo)~~ **LISTO** (ronda 11).
2. **F14 — modelo de complejidad**: P14.1, P14.2 **LISTO** (ronda 12); P14.3 **LISTO**
   (`verLang_inNP`: `InNP verLang`, ronda 17); P14.6 **EN CURSO** (mínimo hecho).
   Siguen: **P14.4** (Cook-Levin: etapas 1-4b-3 LISTO, faltan 4b-4..7), **P14.5** (Teo 7.3 / Cor 7.4 con el modelo),
   **P14.6b** (Teo 7.4 colapso), **P14.7** (Teo 7.2).
3. **P4.1** inclusiones (Prop. 3.1): (a) **LISTO** (ronda 19: `cube_isAffineSet`,
   `adsopPieces_one`, `adsopPieces_of_isDsop`) y (c) **LISTO** (ronda 18); falta (b) ZDD.
   **P4.3** (Teo. 3.4): LISTO para filas independientes (ronda 19); el caso general pide
   rango–nulidad sobre `𝔽₂` (dim ker + rango = n).

4. **P5.1–P5.4** elevación prima: `N_F^+`, `N_F^-`, perfil, `ω(N_F^-) = log2 τ(N_F^-)`.
   Nota: en el núcleo no hay `Nat.Prime` ni Bezout (`Nat.gcd_eq_gcd_ab`), así que P5.x
   exige construir antes la aritmética prima (Bezout → lema de Euclides → unicidad de la
   factorización) o un sustituto abstracto.
5. **P4.4** (composición por regiones, backdoor, treewidth), **P10.x**, **P13.3** (Lema 6.1 de
   Zhang: aritmética exacta en `Z[i]`, viable en core), **P14.4** (Cook-Levin) como candidatos
   siguientes. El caso general de **P4.3** (rango–nulidad) no lo necesita ninguno de los
   teoremas del corpus que quedan.
   viable en core) como candidatos siguientes.

Cada paso se cierra actualizando la columna "Estado" de la tabla maestra.

### Cifras de la ronda 31 (reubicación del paquete, verificada)

- **Sitio**: este plan vive en `docs/PLAN_PRUEBAS_LEAN.md`; la biblioteca pasa de `lean/`
  a **`riveros-lean/`**.
- **Paquete Lake listo para importar** (al estilo de Mathlib):
  - `lakefile.toml`: `name = "riveros"`, `[[lean_lib]] name = "Riveros"`,
    `roots = ["Riveros"]`, **sin `[[require]]`** (los 32 módulos sólo importan `Init`).
  - `Riveros.lean` nuevo: raíz que importa los 32 módulos; `import Riveros` trae todo.
  - `lake-manifest.json` regenerado con `"packages": []`.
  - **Prueba de consumidor**: proyecto aparte con
    `[[require]] name = "riveros" path = "../riveros-lean"` + `import Riveros` +
    `#check` de `mask_testBit`, `rowOK_iff`, `tseitin_sat_iff`, `dispatch_row` y un
    `example` nuevo por `decide` → `lake build` **exit 0, 73 jobs**.
  - `lean riveros-lean/Riveros/SATEquation.lean` sigue saliendo 0 (sin Lake).
- **Limpieza**:
  - `scratch/` eliminado (531 ficheros, 5,3 MB de sondas); tres ficheros útiles
    rescatados a `verify/`: `check_axioms.lean`, `verify_cubediff.lean`,
    `eval_cubediff.lean`. `mathlib_probe.lean` retirado (ya no hay Mathlib en el
    paquete).
  - `.lake/packages` (7 098 MB: Mathlib v4.37.1 y sus 8 dependencias) movido fuera del
    paquete a `Ariadna/.lean-packages/packages`, con `README.md` que explica cómo
    devolverlo. No se borró porque sin red no se puede volver a descargar.
  - `.lake/build` y `lake-manifest.json` regenerados; el paquete ocupa ahora ~30 MB.
- **Verificaciones repetidas tras el movimiento** (todo en `riveros-lean/`):
  - `lake build` → exit 0, **69 jobs** (32 módulos + la raíz `Riveros`).
  - `lake env lean verify/check_axioms.lean` → exit 0, **791** `#print axioms`
    (744 con axiomas, 47 sin), **0 `sorryAx`**, 0 errores.
  - `lake env lean verify/verify_cubediff.lean` → exit 0, misma salida esperada
    `(9,0) (81,0) (729,0) (6561,0) / (7,0) (49,0) (343,0) (2401,0) / (1,0)`.
- `README.md` del paquete reescrito: estructura, uso como dependencia, verificación y
  relación con la obra.

### Cifras de la ronda 30 (verificadas)

- `lake build` (tras borrar `.lake/build/lib/lean/Riveros` y `.lake/build/ir/Riveros`:
  **reconstrucción limpia**): exit 0, **67 jobs**; 32 módulos `Riveros/*.lean`,
  **16503** líneas, **897** teoremas, **285** definiciones.
- `lake env lean check_axioms.lean`: **791** `#print axioms` (744 con axiomas, 47 sin
  axiomas); axiomas usados: sólo `propext`, `Classical.choice`, `Quot.sound`; **0**
  `sorryAx`; **0** errores.
- Avisos del compilador: 197, **todos en módulos de rondas 1-21** (deprecaciones
  `if_pos`/`if_neg`, argumentos `simp` sin usar). Los 6 módulos nuevos
  (`Tableau`, `Circuit`, `Builder`, `Trans`, `Mux`, `Dispatch`) compilan **sin avisos**.
  Es deuda de estilo, no fallo: no toca axiomas ni enunciados.
- **P14.4 etapa 4b-3** — módulo nuevo `Dispatch.lean` (305 líneas, 11 teoremas): el
  combinador que ensambla las ramas por instrucción.
  - `dtermGates B m f` (`m` puertas `conj (sel_j) (f j)`), `dtermGates_length`,
    `dtermGates_getElem?_eq`, `dtermGates_getElem`, `dtermGates_wf`,
    **`dtermGates_val`**: el término `j` vale `isUnary off j x ∧ (vars x gs)_{f j}`.
  - **`dispatchGates B m off f`** = selectores + términos + cadena OR
    (`dispatchGates_length` = `4m-1`), `dispatchGates_wf`,
    **`dispatchGates_val`**: la salida (variable `B + 4m - 2`) vale
    `(vars x gs)_{f (decUnaryAt m off x)}`.
  - **`isPc_onehot`**: en una fila válida `isPc j ↔ j = pc`.
  - **`dispatch_row`**: leído sobre la fila, con el campo `pc` (`L+1` bits) de selector,
    la salida es `(vars x gs)_{f pc}` — la forma exacta en que se ensamblan las 18 ramas.
  - No vacuidad: `exCfg_wf`, y un `example` que **instancia** `dispatchGates_val` sobre la
    fila de juguete (devuelve `f 1 = 4`).
- **Revisión adversarial** (bucle: se repite hasta que una pasada sale limpia):
  1. *Higiene*: 0 `sorry`/`admit`/`native_decide`/`unsafe`/`set_option`/`#eval`/`partial`
     en código (las únicas apariciones de esas palabras están en prosa de comentarios).
  2. *Reconstrucción limpia* de la biblioteca (oleans borrados) y `lake build`: 0 errores.
  3. *Axiomas*: `check_axioms.lean` regenerado con **todos** los teoremas de los 6 módulos
     nuevos (148 nombres, incluidos los que llevan `?` en el nombre) → 0 errores, 0 `sorryAx`.
  4. *Enunciados*: leídos los 14 teoremas de cabecera (`rowOK_iff`, `tseitin_sat_iff`,
     `var_agree`, `isPc_iff_pc`, `jmp_row`, `muxGates_val`, `orChain_val`,
     `dispatchGates_val`, `dispatch_row`, `isPc_onehot`, …) y comprobada la no vacuidad
     por instancias.
  5. *Cabeceras de documentación*: comprobación automática de que **todo identificador
     citado entre backticks en la cabecera de los 6 módulos nuevos existe** como
     declaración (0 inexistentes tras filtrar variables y constructores). Así se
     detectó y corrigió la cabecera obsoleta de `Mux.lean` (`orChain_spec`,
     `4m-2`/`B + 4m - 3`), que ahora dice `orChain_val`, `4m-1` y `B + 4m - 2`.
  6. Defectos corregidos en la revisión: hipótesis redundantes en `dtermGates_val`
     (`hm`) y `dispatchGates_wf` (`hrm`), lema basura `muxGates_cat2` (`A = A`) borrado,
     líneas obsoletas en `check_axioms.lean` (`muxGates_cat2`, `selGates_getElem`), y
     dos `example` de juguete que no instanciaban ningún teorema sustituidos por
     instancias reales de `muxGates_read` y `dispatchGates_val`.
- **`README.md`** nuevo en la carpeta: qué hace el proyecto, cómo se verifica, tabla de
  los 32 módulos por grupo, teoremas de cabecera, relación con la obra de Riveros
  (`knowledge/riveros/riveros_obras_completas/`) y estatuto.

**P14.4 - siguiente ronda**: las ramas por instrucción (4b-4). Con `dispatch_row` y
`muxGates_val` cada rama es mecánica: 16 operaciones son copias/desplazamientos de
campo (`push`, `pop`, `next`, `reset`, `clearAux`, `outTrue/False`, `flipOut`,
`swapInAux`, `inputToAux`, `witNext`, `resetW`, `clearWit`, `flagTrue/False`, `accFalse`);
12 leen bit a posición variable (`readBitToOut`, `readBitPush`, `readBitNext`,
`orReadNext`, `witBitToFlag`, `readBitToFlag`, `orAccWitBit`, `orAccNotWitBit`,
`andOutAcc`, `outAndFlag`, `auxHeadToOut`, `witPrependOut`); `br c e` (cinco condensados
son un bit, `readEnd` es comparar dos unarios), `enter`/`enterB`, `loopStep`. Después:
el constructor `cnfBuilder` con cota `IsPolyComputable`, la corrección (con `WF`
preservada por `stepCfg` bajo el presupuesto de tamaño) y el ensamblaje
`NPHard satLang` / `InNPComplete satLang`.

### Cifras de la ronda 29 (verificadas)

- `lake build`: exit 0, **65 jobs**; 31 módulos `Riveros/*.lean`, **16142** líneas de Lean
  (`Mux.lean` 672 líneas, 46 teoremas).
- `lake env lean check_axioms.lean`: **777** `#print axioms` (729 con axiomas, 48 sin
  axiomas); **0** `sorryAx`; **0** errores.
- **P14.4 Cook-Levin, etapa 4b-2 COMPLETA** — el **mux unario** (leer un bit a posición
  variable, lo que hacen `input.getD read`, `wit.getD wread`, `auxHeadToOut`, …).
  - `orVars v l` = OR de los bits de las variables de `l`; `orVars_cons`, `orVars_append`,
    **`orVars_map`** (`orVars v (l.map f) = l.any (fun a => v.getD (f a) false)`),
    `orVars_vars_append` (estabilidad bajo bloques).
  - `any_eq_of_iff`, `bool_eq_of_iff`; **`any_and_of_unique`**: si los selectores `f` son
    uno-calientes en `k` dentro de `range m`, entonces
    `(range m).any (fun j => f j && g j) = g k`.
  - **`orChain N acc vs`**: cadena de disyunciones; la puerta `k` es `disj` del acumulador y
    de `vs[k]`, y el acumulador pasa a ser la variable `N + k`. `orChain_cons`,
    `orChain_length`; **`orChain_wf`** y **`orChain_val`** (el valor de la última puerta es
    `getD acc || orVars vs`). La clave técnica: la inducción cuantifica `gs` **dentro**
    del paso (`∀ x gs, GateWFList x gs → ∀ acc N, N = |x| + |gs| → …`), porque al añadir
    la primera disyunción cambia la longitud de la base; con `gs` fijo fuera del
    `induction` la hipótesis no aplica (era el fallo de la ronda 28).
  - `termVars B m = (range m).map (fun j => B + (2m-1) + j)`.
  - **`muxGates B m off bo`** = `selGates ++ termGates ++ orChain (B+3m-1) (B+2m-1) (termVars)`
    (**`4m-1` puertas**: `muxGates_length`), **`muxGates_wf`** y
    **`muxGates_val`**: con `prefUnit`/`topZero` en el campo `off` (`m` bits) y `m ≥ 1`,
    $$(\mathrm{vars}\;x\;(gs ++ \mathrm{muxGates}\;B\;m\;off\;bo))_{B + 4m - 2}
      = x_{\mathrm{bo} + \mathrm{decUnaryAt}\;m\;off\;x},$$
    es decir, la variable de salida vale **el bit de la fila en la posición que indica el
    campo unario** (lo que `input.getD read` etc. leen). Corolario `muxGates_read`.
  - 5 `example` por `decide` sobre la fila de juguete (`L=2, D=1, cfgLen=32`): el mux con
    `|input|` como selector lee `input[1] = false`; con `read = 1` (`oRd = 8`) lee también
    `false`; `decUnaryAt 3 (oInp 2 1) = 1`.
- **Lo que aporta**: **todas** las lecturas a posición variable del `istep` quedan ahora
  disponibles como circuitos con teorema de corrección. Es la última pieza que
  faltaba para escribir las ramas por instrucción.

**P14.4 - siguiente ronda**: las ramas por instrucción (4b-3). Con `muxGates_val`,
`pcBlock`, `isPc_iff_pc` y el marco `Builder`, cada rama es mecánica:
- 16 operaciones son copias/desplazamientos de campo (`push`, `pop`, `next`, `reset`,
  `clearAux`, `outTrue/False`, `flipOut`, `swapInAux`, `inputToAux`, `witNext`, `resetW`,
  `clearWit`, `flagTrue/False`, `accFalse`);
- 12 leen bit a posición variable → `muxGates_val`
  (`readBitToOut`, `readBitPush`, `readBitNext`, `orReadNext`, `witBitToFlag`,
  `readBitToFlag`, `orAccWitBit`, `orAccNotWitBit`, `andOutAcc`, `outAndFlag`,
  `auxHeadToOut`, `witPrependOut`);
- `br c e` (5 condensados son un bit; `readEnd` es comparación de dos unarios),
  `enter`/`enterB` (desplazamiento de pila), `loopStep` (test sobre la cima).

### Cifras de la ronda 28 (verificadas)

- `lake build`: exit 0, **65 jobs**; 31 módulos `Riveros/*.lean`, **15763** líneas de Lean
  (`Mux.lean` nuevo, 293 líneas, 24 teoremas).
- `lake env lean check_axioms.lean`: **755** `#print axioms` (711 con axiomas, 44 sin
  axiomas); **0** `sorryAx`; **0** errores.
- **P14.4 Cook-Levin, etapa 4b-2 (parcial)** — `Mux.lean`: las puertas del **mux unario**
  (leer un bit a posición variable, que es lo que hacen `input.getD read`,
  `wit.getD wread`, …).
  - `gateOK_of_wfList`: **`GateWFList` implica `GateOK`** (es `vars_gate`); por tanto la
    corrección de un bloque de puertas se reduce a una condición **local y
    aritmética** sobre las referencias. Es lo que hizo manejable todo lo demás.
  - `gateWFList_prefix`, `gateWFList_append` (pegar bloques), **`block_val`** (el valor de
    la `k`-ésima puerta de un bloque es su evaluación), `getD_vars_append_blk` (los
    valores anteriores no cambian), `getD_vars_to_x` (un bit de la fila se lee igual a
    través de cualquier bloque).
  - `isUnary_zero`, `isUnary_succ`: las dos formas de `isUnary`.
  - `selIdx m j = if j = 0 then 0 else m + (j-1)`; **`selGates B m off`** (`2m-1` puertas:
    `m` negaciones y `m-1` conjunciones), `selGates_length`,
    `selGates_getElem?_neg/conj`; **`selGates_wf`** y **`selGates_val`**:
    $$(\mathrm{vars}\;x\;(gs ++ \mathrm{selGates}\;B\;m\;off))_{B + \mathrm{selIdx}\;m\;j}
       = \mathrm{isUnary}\;off\;j\;x.$$
  - **`termGates B m bo`** (`m` puertas), `termGates_length`, `termGates_getElem?_eq`;
    **`termGates_wf`** y **`termGates_val`**:
    $$(\mathrm{vars}\;x\;(gs ++ \mathrm{selGates} ++ \mathrm{termGates}))_{B + (2m-1) + j}
       = \mathrm{isUnary}\;off\;j\;x \wedge x_{bo + j}.$$
- **Lo que no convergió esta ronda**: la **cadena OR** (`orChain`/`orChain_wf`/
  `orChain_val`) que combina los `m` términos con `any_and_of_unique`, y por tanto el
  teorema final `muxGates_val`. La causa es técnica: la inducción sobre la lista de
  términos tiene que **cuantificar la lista base `gs` dentro del paso inductivo** (al
  añadir la primera disyunción cambia `|gs|`), y la versión escrita con `gs` fijo fuera
  del `induction` no permite aplicar la hipótesis. Se deja fuera del módulo (no hay
  `sorry`): el archivo compila con las secciones verificadas.

**P14.4 - siguiente ronda**: cerrar la cadena OR (reformulando la inducción con
`∀ gs` dentro) y el teorema `muxGates_val`; después las ramas por instrucción
(`doOp`/`br`/`enter`/`loopStep`), el constructor, la corrección y el ensamblaje.

### Cifras de la ronda 27 (verificadas)

- `lake build`: exit 0, **63 jobs**; 30 módulos `Riveros/*.lean`, **15470** líneas de Lean
  (`Builder.lean` 250, `Trans.lean` 171, nuevos).
- `lake env lean check_axioms.lean`: **734** `#print axioms` (691 con axiomas, 43 sin
  axiomas); **0** `sorryAx`; **0** errores.
- **P14.4 Cook-Levin, etapa 4b-1/7** — dos módulos nuevos.

  **(a) `Builder.lean`: marco composicional** (permite construir el circuito de una
  transición añadiendo puertas, sin volver a demostrar nada global).
  - `GateOK x gs` (la variable de la puerta `k` vale su función en `vars x gs`),
    `GateWFList x gs` (referencias antes de `|x| + k`), `GateSpec := GateOK ∧ GateWFList`.
  - Lemas locales: `vars_append_single`, `getD_vars_append_single`,
    `getD_vars_append_single_new`, `eval_congr_snoc`, `eval_new_eq`, `last_gate_getElem`.
  - **Extensión**: `gateOK_extend`, `gateWFList_extend`, y las cuatro puertas
    `gateSpec_neg`, `gateSpec_conj`, `gateSpec_disj`, `gateSpec_const`.
  - **Restricción**: `gateSpec_restrict` (quitar la última puerta conserva el invariante).
  - `gateOK_last`: el valor de la última puerta.
  - **`var_agree`**: si `|x| = |y|`, `x` e `y` coinciden en las entradas y ambos satisfacen
    `GateOK` para la misma lista de puertas, entonces `vars x gs` y `vars y gs` coinciden
    en **todas** las variables. Es el lema que hace que sólo haya que verificar puerta a
    puerta. Se prueba por `snoc_induction` (inducción por la cola, vía `List.reverse`).

  **(b) `Trans.lean`: despacho por contador de programa.**
  - `isUnary off j v = ¬v_{off+j} ∧ (j = 0 ∨ v_{off+j-1})` y
    **`isUnary_iff`**: coincide con `decUnaryAt` (vía `unary_val_iff`).
  - `isPc L D j v := isUnary (oPc L D) j v` y **`isPc_iff_pc`**:
    `rowOK L D v → j < L+1 → (isPc L D j v ↔ (decCfg L D v).pc = j)`.
  - **`encBit_pc_free`**: fuera del campo `pc` (`oCsN L D ≤ i`), `encBit` no depende de `pc`.
  - `pcBlock L t` (bloque de `L+1` constantes), `pcBlock_length`, `gateSpec_pcBlock`,
    `pcBlock_getD` (la variable `k` vale `decide (k < t)`).
  - **`jmp_row`**: para `rowOK L D x` y `t ≤ L`, la fila de salida es la de
    `encCfg L D ⟨t, (decCfg x).cs, (decCfg x).st⟩` (bloque `pc := t` y copias de los
    demás campos, sin puertas).
  - `absorb_row`, `absorb_iff`: con `pc = endPc` no se necesitan puertas (`vars x [] = x`).

- **Lo que falta de 4b** (ronda siguiente): las ramas por instrucción. Cada campo de la
  fila `t+1` es `⋁_{j < clen p} (isPc j ∧ f_j)` con `f_j` el circuito de la instrucción
  `code j`: `doOp o` (28 operaciones: 20 son copias/desplazamientos de campo —`push`,
  `pop`, `next`, `clearAux`, `outTrue`, `outFalse`, `flipOut`, `swapInAux`,
  `inputToAux`, `witNext`, `resetW`, `clearWit`, `flagTrue`, `flagFalse`, `accFalse`,
  `reset`, …— y 8 leen bit a posición variable: `readBitToOut`, `readBitPush`,
  `readBitNext`, `orReadNext`, `witBitToFlag`, `readBitToFlag`, `orAccWitBit`,
  `orAccNotWitBit`, `andOutAcc`, `outAndFlag`, `auxHeadToOut`, `witPrependOut`, que
  necesitan el **mux unario** `⋁_k (isPc_k(·) ∧ v_k)`), `br c e` (`Cond.eval` de los seis
  condensados), `enter k e` y `enterB b e` (desplazamiento de pila), `loopStep` (test
  sobre la cima de la pila). Después: la OR disjunta sobre `j`, el constructor
  `cnfBuilder` con cota `IsPolyComputable`, la corrección (con `WF` preservada por
  `stepCfg`) y el ensamblaje `NPHard satLang` / `InNPComplete satLang`.

### Cifras de la ronda 26 (verificadas)

- `lake build`: exit 0, **59 jobs**; 28 módulos `Riveros/*.lean`, **15049** líneas de Lean
  (`Circuit.lean` nuevo, 463; `Tableau.lean` 848 con la sección 8).
- `lake env lean check_axioms.lean`: **707** `#print axioms` (664 con axiomas, 43 sin
  axiomas); **0** `sorryAx`.
- **P14.4 Cook-Levin, etapa 4b-pre/7** — dos piezas:

  **(a) `Circuit.lean`: circuitos y Tseitin** (el puente entre una función booleana de la
  fila y una CNF de tamaño lineal).
  - `Gate := const b | conj a b | disj a b | neg a` (los `Nat` son variables: entradas o
    puertas anteriores), `Gate.refs`, `Gate.eval`, `Gate.eval_congr`;
    `Circuit := {arity, gates, out}`.
  - Semántica: `vars v gs` (entradas `v` y luego valores de las puertas);
    `vars_length`, `vars_stable` (las entradas no cambian), `vars_head`, `vars_append`,
    `vars_append_getD`, `vars_gate` (**la variable de la puerta `k` vale su función**),
    `take_getElem_drop`, `drop_eq_getElem_cons`.
  - `gateClauses m k g`: 1 cláusula (constante), 3 (conj/disj), 2 (neg);
    **`gateClauses_holds`** (si la variable vale su función, las cláusulas se satisfacen)
    y **`gateClauses_force`** (recíproco).
  - `tseitinGates`, `tseitin := [[(out,true)]] ++ tseitinGates`, `gateWF`,
    `Circuit.wf`; `tseitinGates_holds`, `tseitin_of_eval` (extensión),
    `tseitin_force` (forzado), `agree_of_force` (acuerdo por inducción sobre las puertas).
  - **`tseitin_sat_iff`**: con `c.wf = true` y `|x| = c.arity`,
    $$(∃ v,\ \mathrm{cnfSat}\ (\mathrm{tseitin}\ c)\ v = \mathrm{true} ∧ v|_{	ext{entradas}} = x)
      \iff c.\mathrm{eval}\ x = \mathrm{true}.$$
  - 4 `example` por `decide` sobre `exCircuit = x₀ ∧ (x₁ ∨ ¬x₀)`.

  **(b) `Tableau.lean` §8: despacho unario.**
  - **`unary_val_iff`**: en un campo unario bien formado (prefijo + tope),
    $$\mathrm{decUnaryAt}\ m\ off\ v = j \iff v_{off+j} = \mathrm{false} \wedge (j = 0 ee v_{off+j-1} = \mathrm{true}).$$
    Es decir: «campo = j» es una condición de **dos bits** de la fila.
  - **`pc_val_iff`**: corolario para el contador de programa:
    `(decCfg L D v).pc = j ↔ v_j = false ∧ (j = 0 ∨ v_{j-1} = true)`.
  - Consecuencia para 4b: el *dispatch* `istep (code pc)` no necesita comparador; la
    condición «la instrucción es la de la dirección `j`» es una conjunción de dos
    literales de la fila, y el circuito de transición es una OR sobre `j` de
    `isPc j ∧ f_j`, con `f_j` de tamaño `O(L)` (lecturas indirectas por mux unario).

- **Lo que falta de 4b** (siguiente ronda): los circuitos por operación. Cada campo de la
  fila `t+1` es una OR sobre las direcciones `j < clen p` de `isPc j ∧ f_j(campo)`, con
  `f_j` dado por la instrucción `code j`: `doOp o` (28 operaciones, cada una copia o
  desplaza campos: `push`, `pop`, `clearAux`, `next`, `reset`, `readBitToOut`,
  `readBitPush`, `readBitNext`, `orReadNext`, `outTrue/False`, `flipOut`, `swapInAux`,
  `auxHeadToOut`, `inputToAux`, las de `wit`/`flag`/`acc`, `witPrependOut`, `outAndFlag`),
  `br c e` (`Cond.eval`: `outIs`, `readLt`, `auxEmpty`, `flagIs`, `readEnd`, `accIs`),
  `jmp`, `enter`, `enterB` (`Bound.val`: `inputLen`, `auxLen`, `readPos`), `loopStep`.
  Las lecturas indirectas (`input.getD read`, `wit.getD wread`) son muxes sobre `L`
  posiciones con el unario `read`/`wread` como selector — precio `O(L)` por bit.

### Cifras de la ronda 25 (verificadas)

- `lake build`: exit 0, **57 jobs**; 27 módulos `Riveros/*.lean`, **14547** líneas de Lean
  (nuevo: `Tableau.lean`, 809).
- `lake env lean check_axioms.lean`: **709** `#print axioms` (664 con axiomas, 45 sin
  axiomas); **0** `sorryAx`.
- **P14.4 Cook-Levin, etapa 4a/7** (`Tableau.lean`): cláusulas sobre vectores de bits y
  **cláusulas estructurales de fila** (las que no dependen del programa).
  - Andamiaje: `Lit := Nat × Bool`, `Cl`, `Cnf`, `litHolds`, `clTrue`, `cnfSat`,
    `cnfSat_append`, `cnfSat_flatMap`, `cnfSat_flatten`, `clTrue_pair`, `clTrue_single`,
    `litHolds_true/false`.
  - Familias: `prefClauses m off` (`bit_i ∨ ¬bit_{i+1}`), `topClauses m off`
    (`¬bit_{m-1}`), `padClauses L off` (`¬cont_i ∨ bit_i`), `tailClauses D L`
    (`len_j ∨ ¬celda_j[0]`), con `cellOff L D j = oCs L D + j*(L+1)`; cada una
    equivale a su condición semántica: `prefClauses_sat` (`prefUnit`),
    `topClauses_sat` (`topZero`), `padClauses_sat` (`padClosed`), `tailClauses_sat`
    (`tailClosed`).
  - **`bits_of_pref`**: si `bit_{i+1} → bit_i` en un campo de `m` bits entonces
    `bit_i = [i < decUnaryAt m off v]` (el conteo es el del decodificador de la etapa 3);
    auxiliares `countP_le_of_imp`, `true_down`, `decUnaryAt_le`,
    `decUnaryAt_le_of_top`, `natMin_eq_of_le`, `le_of_natMin_le`, `natMin_le_of_le`.
  - `formPieces` (19 bloques), `formClauses`, `rowOK L D v` (`|v| = cfgLen` y CNF de forma),
    `rowOK_length`, `rowOK_sat`, `form_of_sat` (extrae las 19 condiciones).
  - **`rowOK_enc`**: `WF L D c → rowOK L D (encCfg L D c) = true`; auxiliares
    `pref_sat_of_decide`, `top_sat_of_decide`.
  - **`encCfg_decCfg`** y **`wf_decCfg`**: `rowOK L D v = true → encCfg L D (decCfg L D v) = v`
    y `WF L D (decCfg L D v)`; auxiliares `decCfg_cs_length`, `decCfg_cs_getD`,
    `dataField_getD_eq`, `flags_getD_eq`, `readBits_shift/length'/getD_lt/getD_ge`,
    `mem_take_imp`, `encBit_decCfg` (9 regiones).
  - **`rowOK_iff`**: `rowOK L D v = true ↔ ∃ c, WF L D c ∧ v = encCfg L D c`.
  - 3 `example` por `decide`: `rowOK 2 1 (encCfg 2 1 exCfg) = true`,
    `decCfg 2 1 (encCfg 2 1 exCfg) = exCfg`, y una fila con `pc` lleno de unos es inválida.
- **Lo que aporta**: la fila del tableau queda caracterizada por una CNF de tamaño
  `O(L^2 + L·D)` **sin depender del programa**: `rowOK L D v ↔ v` es exactamente
  `encCfg L D c` para una única `c` bien formada. Es el predicado sobre el que la etapa 4b
  escribe las cláusulas de transición (cada bit de la fila `t+1` depende de a lo sumo 2
  bits de la fila `t`).

**P14.4 - etapas restantes** (sin `sorry`):

4. (b) cláusulas de **transición** fila a fila (la relación local `stepCfg` en CNF);
5. constructor `cnfBuilder : Prog → Prog` con cota `IsPolyComputable`;
6. corrección (la CNF es satisfacible sii hay testigo que acepta): incluye probar que
   `WF` se preserva por `stepCfg` bajo el presupuesto `L0 s + 2*cost p s ≤ L` (los
   contadores que se apilan son `n ≤ L/2` por `iterCost n ≥ n`, o `Bound.val b s ≤ L0 s`;
   y `pc ≤ clen p` pide `clen p ≤ L` como hipótesis);
7. ensamblaje: `NPHard satLang`, `InNPComplete satLang`.

### Cifras de la ronda 24 (verificadas)

- `lake build`: exit 0, **55 jobs**; 26 módulos `Riveros/*.lean`, **13738** líneas de Lean
  (nuevo: `Config.lean`, 929).
- `lake env lean check_axioms.lean`: **668** `#print axioms` (623 con axiomas, 45 sin
  axiomas); **0** `sorryAx`.
- **P14.4 Cook-Levin, etapa 3/7** (`Config.lean`): la configuración `(pc, cs, s)` como
  vector de bits de longitud fija `cfgLen L D` (`L` = cota `L0`, `D` = profundidad de la
  pila).
  - Campos: `pc` (`L+1`), `|cs|` (`D+1`), `cs` (`D` celdas de `L+1`), `read`, `wread`,
    `out, flag, acc` (3 bits) y las cintas `input`, `wit`, `aux` como
    `dataField L w = unary (L+1) |w| ++ pad L w`: la longitud en unario va **delante** del
    contenido rellenado (sin ella `[]` y `[false]` colapsarían).
  - Todos los números en **unario** (`unary m k`: el bit `i` vale `i < k`); offsets `oPc`,
    `oCsN`, `oCs`, `oRd`, `oWrd`, `oFl`, `oInp`, `oWit`, `oAux`, `cfgLen`, con
    `offsets_lt` y las ecuaciones `oCs_eq`, `oRd_eq`, `oWrd_eq`, `oFl_eq`, `oInp_eq`,
    `oWit_eq`, `oAux_eq`, `cfgLen_eq` (todas `rfl`).
  - `unary_getD`, `getD_append`, `pad_getD`, `countP_range_lt`, `countP_congr_range`,
    `readBits_congr`, `readBits_cons`, `readBits_self`, `stackField_length`,
    `stackField_getD`, `dataField_getD_len`, `dataField_getD_bit`.
  - `encBit`, `encCfg`, `encCfg_length`, `encCfg_getD`, y la lectura por campos:
    `encCfg_pc`, `encCfg_csN`, `encCfg_stack`, `encCfg_rd`, `encCfg_wrd`, `encCfg_flags`,
    `encCfg_out/flag/acc`, `encCfg_inp_len/bit`, `encCfg_wit_len/bit`,
    `encCfg_aux_len/bit`.
  - `decUnaryAt`, `decUnaryAt_eq`, `range_map_getD`, `decCfg`, **`decCfg_enc`**
    (`WF L D c -> decCfg L D (encCfg L D c) = c`) y **`encCfg_inj`** (inyectividad sobre
    configuraciones bien formadas).
  - `WF L D c` = `pc <= L`, `|cs| <= D`, contadores `<= L`, cursores `<= L`, cintas `<= L`;
    **`wf_of_L0`** (la cota `L0` da las cotas de cintas y cursores) y **`wf_initCfg`**.
  - `packCfg`, `stepPure`, `stepCfg` (`istep` con absorción en `pc = endPc`),
    `stepCfg_absorb`, `citer`, `reachI_succ_imp`, `stepCfg_pack`, **`reachI_stepCfg`**:
    `ReachI code lo hi n c s c' s'` con `hi <= endPc` implica
    `citer n (stepCfg code endPc) (packCfg c s) = packCfg c' s'`.
  - 8 `example` por `decide`: `cfgLen 2 1 = 32`, `(encCfg 2 1 exCfg).length = 32`,
    ida y vuelta `decCfg 2 1 (encCfg 2 1 exCfg) = exCfg`, `WF 2 1 exCfg`, y bits de los
    campos (`oInp`, `oInp+3`, celda 0 de la pila: `true, true, false`).
- **Lo que aporta**: la fila `t` del tableau es un vector de bits de longitud `cfgLen L D`;
  la codificación es inyectiva y la transición es la iteración de `stepCfg`. Con el
  unario, cada bit de la fila `t+1` depende de a lo sumo 2 bits de la fila `t` más
  constantes del programa, que es lo que la etapa 4 necesita para las cláusulas locales.

**P14.4 - etapas restantes** (sin `sorry`):

4. cláusulas locales (inicial, transición bit a bit, final) y tabla de variables
   `var t i` sobre `cfgLen L D`;
5. constructor `cnfBuilder : Prog -> Prog` con cota `IsPolyComputable`;
6. corrección (la CNF es satisfacible sii hay testigo que acepta): incluye probar que
   `WF` se preserva por `stepCfg` bajo el presupuesto `L0 s + 2*cost p s <= L` (los
   contadores que se apilan son `n <= L/2` por `iterCost n >= n`, o
   `Bound.val b s <= L0 s <= L`, y `pc <= clen p` pide `clen p <= L` como hipótesis);
7. ensamblaje: `NPHard satLang`, `InNPComplete satLang`.

### Cifras de la ronda 23 (verificadas)

- `lake build`: exit 0, **53 jobs**; 25 modulos `Riveros/*.lean`, **12809** lineas
  (nuevo: `CompileMachine.lean`, 728).
- `lake env lean check_axioms.lean`: **597** `#print axioms` (560 con axiomas, 37 sin
  axiomas); **0** `sorryAx`.
- **P14.4 Cook-Levin, etapa 2/7** (`CompileMachine.lean`): compilacion de `Prog` a codigo
  plano con `pc : Nat` y pila de contadores `List Nat`.
  - `Instr` (`doOp`, `br c e`, `jmp t`, `enter k e`, `enterB b e`, `loopStep e bp`),
    `istepI`/`istep`, direcciones **absolutas** (`a + 1 + clen p + 1`, ...).
  - `ReachI code lo hi n c s c' s'` (alcance en `n` pasos dentro de `[lo, hi)`),
    `ReachI.trans`, `ReachI_weaken` (ampliar rango), `ReachI_lift` (el alcance solo depende
    de las instrucciones del rango).
  - `clen`, `cblock : Prog -> Nat -> Nat -> Instr` (bloque en la base `a`) y 12 lemas de
    acuerdo con los sub-bloques (`cblock_seq_left/right`, `cblock_ift_head/p/jmp/q`,
    `cblock_rep_head/p/loop`, `cblock_repN_...`).
  - **`flat_all : (p : Prog) -> FlatExec p /\ FlatLoop p`** y **`flat_exec`**: si
    `L0 s + 2 * cost p s <= L`, el bloque lleva `(a, cs)` a `(a + clen p, cs)` con
    `Prog.run p s` en `<= ibound p L` pasos. `ibound` es lineal en `L` y en los literales.
  - `istepI_loopStep_exit/body`: los dos casos del `loopStep` (contador `<= 1` sale;
    `> 1` decrementa y vuelve al cuerpo).
- **Lo que aporta**: el control ya es **datos** (`pc : Nat` y `cal : List Nat`), con cota
  `pc <= clen p` y cada contador `<= max(L, literales)`. Es lo que el tableau necesita para
  que la relacion de transicion sea local y las clausulas se puedan generar sin arboles.

**P14.4 - etapas restantes** (sin `sorry`):

3. codificacion de configuracion como vector de bits de longitud acotada (`aux`, cursores,
   banderas, `pc`, contadores unarios);
4. clausulas locales (inicial, transicion ventana a ventana, final) y tabla de variables;
5. constructor `cnfBuilder : Prog -> Prog` con cota `IsPolyComputable`;
6. correccion (la CNF es satisfacible sii hay testigo que acepta);
7. ensamblaje: `NPHard satLang`, `InNPComplete satLang`.

### Cifras de la ronda 22 (verificadas)

- `lake build`: exit 0, **51 jobs**; 24 modulos `Riveros/*.lean`, **12081** lineas de Lean
  (nuevo: `Machine.lean`, 421).
- `lake env lean check_axioms.lean`: **582** `#print axioms` (547 con axiomas, 35 sin
  axiomas); **0** `sorryAx`.
- **P14.4 Cook-Levin, etapa 1** (`Machine.lean`): control explicito de `Prog` en una
  maquina de pasos elementales con pila de marcos:
  - `Frame` (`exec p`, `loop k p`), `mstep` (coste 1 en operaciones y bifurcaciones, 0 en
    desplegados), `Reach` (alcanzabilidad en `n` pasos), `stepBound : Prog -> Nat -> Nat`;
  - **`reach_all`** (doble induccion estructural): `exec p :: rest` alcanza `rest` con
    `Prog.run p s`; `loop k p :: rest` alcanza `rest` con `iter k (Prog.run p) s`;
  - **`reach_exec`**: desde `[exec p]` se alcanza `[]` con `Prog.run p s` en <= `stepBound p L`
    pasos si `L0 s + 2 * Prog.cost p s <= L`;
  - medidas: `ML s = max |input| |wit| |aux|`, `L0 s = ML s + read + wread`;
    `L0_execOp_le` (crece <= 2 por operacion), `L0_run_le`
    (`L0 (run p s) <= L0 s + 2 * cost p s`), `iterCost_add`, `iterCost_mono_le`, `L0_iter_le`.
- **Por que esta etapa**: el tableau de Cook-Levin solo puede codificar una relacion
  *local* entre configuraciones consecutivas; `Prog.run` es recursion estructural y no deja
  ver el control. Con `Frame`/`mstep` el control es una pila explicita (posicion en el
  programa + contadores de bucle <= L) y el numero de pasos es polinomico (`stepBound`).

**P14.4 - etapas restantes** (plan de trabajo, sin `sorry`):

1. maquina de pasos con control explicito y cota polinomica de pasos: LISTO (ronda 22);
2. compilacion `Prog -> List Instr` con `pc : Nat` y pila de contadores de bucle en `List Nat`
   (misma semantica que `mstep`, control sin arboles);
3. codificacion de configuracion como vector de bits de longitud acotada (`aux`, cursores,
   banderas, `pc`, contadores);
4. clausulas locales (inicial, transicion ventana a ventana, final) y tabla de variables;
5. constructor `cnfBuilder : Prog -> Prog` (programa que emite la CNF) con cota `IsPolyComputable`;
6. correccion: la CNF construida es satisfacible sii existe testigo que hace aceptar;
7. ensamblaje: `NPHard satLang` y `InNPComplete satLang`.

### Cifras de la ronda 21 (verificadas)

- `lake build`: exit 0, **49 jobs**; 23 módulos `Riveros/*.lean`, **11714** líneas.
- `lake env lean check_axioms.lean`: **569** `#print axioms` (534 con axiomas, 35 sin
  axiomas); **0** `sorryAx`.
- F14 (ronda 21, `ComplexityClosure.lean`): `InP_compl` (P cerrado por complemento),
  `InNPComplete_of_polyReduces`, `InCoNPComplete_of_polyReduces`,
  `InNPComplete_iff_of_equiv`, `InNP_sound_of_iff`, `InCoNP_congr`,
  `InNP_and_InCoNP_of_congr`, `InP_congr`, `InNP_congr`, `InNP_sound_congr`,
  `polyReduces_compl`, `polyReduces_congr_left/right`.
- **Obstrucción registrada (P cerrado por ∩ y ∪)**: el modelo tiene una sóla operación que
  modifica `input`: `Op.swapInAux` (intercambia `input` y `aux`). Consecuencias probadas en
  esta ronda (por intento directo, no por conjetura):
  1. Con `DecidesInTime` débil (sin preservación de entrada), `InP ∩` no se prueba: el
     segundo decisor lee una entrada que el primero pudo destruir.
  2. Si se refuerza `DecidesInTime` con `(run p (initSt x aux)).input = x`, entonces
     `InP_of_polyReduces` deja de valer: el compuesto `reset ; p₁ ; prepProg ; q` termina con
     `input = f x`, y no hay forma de recuperar `x` (no existe operación de copia de la
     entrada, y `prepProg` borra `aux`).
  Falta por tanto una pieza de modelo: o bien una operación de **copia** (`input → aux`
  conservando `input`, ya existe `inputToAux`) más una de **restauración** (`aux → input`
  sin borrar `aux`), o bien un registro `inputBackup` de sólo lectura, o una disciplina
  sintáctica sobre `Prog` (prohibir `swapInAux` en decisores). Cualquiera de las tres
  cierra `InP ∩`, `InP ∪`; la tercera es la más limpia (no toca `St` ni `Op`).

### Cifras de la ronda 20 (verificadas)

- `lake build`: exit 0, **49 jobs**; 23 módulos `Riveros/*.lean`, **11623** líneas de Lean
  (nuevos: `AffineGen.lean` 485, `ComplexityClosure.lean` 399; `Complexity.lean` = 565 con
  2 ops y `IsPolyComputable`/`InNP` redefinidos con testigo).
- `lake env lean check_axioms.lean`: **559** `#print axioms` (524 con axiomas, 35 sin
  axiomas); **0** `sorryAx`.
- P4.3 **cerrado**: `linSys_reduce` (toda familia → insatisfacible o independiente),
  `linSat_reduce`, `affine_teo34_general`, `linSys_indep_consistent`,
  `linSys_dim_unique`, `linSys_mem_iff_zero`, 5 `example` por `decide`.
- F14 (clausuras): `InP_of_polyReduces`, `InNP_sound_of_polyReduces`,
  `InNP_of_polyReduces`, `InCoNP_sound_of_polyReduces`, `InP_compl`,
  `InCoNPComplete_of_InNPComplete`, `InP_of_NPHard`, `InNPComplete_collapse`,
  `InP_of_InCoNPComplete`, `InCoNP_subset_InP_of_NPComplete`.
- Modelo: `IsPolyComputable` exige conservar el testigo (`∀ x w`); `InNP` usa dos cotas
  (`bw` testigo, `bc` tiempo para **todo** testigo); ops nuevas `witPrependOut`,
  `outAndFlag`; `resetAll`, `cleanKeepWit`.

### Cifras de la ronda 19 (verificadas)

- `lake build`: exit 0, **45 jobs**; 21 módulos `Riveros/*.lean`, **10698** líneas de Lean
  (nuevo: `Affine.lean`, 995), todos `import Init` o cadena desde él (sin Mathlib).
- `lake env lean check_axioms.lean`: **519** `#print axioms` (484 con axiomas —todos con
  `propext`, 103 de ellos sólo `[propext]`— y 35 sin axiomas); **0** `sorryAx`; ningún
  `sorry` en el código. Los 31 teoremas nuevos: axiomas estándar (`propext`,
  `Classical.choice`, `Quot.sound`); `adsopPieces_one`, `dot_maskV`, `sign_maskV`,
  `sign_sumRows`, `ite_mul_split`, `sumAll_ind`, `prodFin_ind` sólo `[propext]`.
- P4.3 parcial y P4.1(a) cerrados: `linSys_walsh_ne_zero_iff`, `linSys_walsh_mul_value`,
  `linSys_satCount`, `fourierSparsity_linSys`, `affine_teo34`, `parity_teo34`,
  `cube_isAffineSet`, `adsopPieces_one`, `adsopPieces_of_isDsop`.
- 4 `example` por `decide` (`satCount` y `fourierSparsity` de la paridad y de un sistema de dos filas).

### Cifras de la ronda 18 (verificadas)

- `lake build`: exit 0, **43 jobs**; 20 módulos, **9703** líneas de Lean (nuevo:
  `FourierSparsity.lean`, 673), todos `import Init` o cadena desde él (sin Mathlib).
- `lake env lean check_axioms.lean`: **488** `#print axioms` (453 con axiomas —todos con
  `propext`, 96 de ellos sólo `[propext]`— y 35 sin axiomas); **0** `sorryAx`; ningún
  `sorry` en el código.
- P4.1(c) cerrado: `walsh_cubeInd_eq`, `walsh_cubeInd_ne_zero_iff`, `satCount_suppIn`,
  `fourierSparsity_cubeInd`, `walsh_famInd`, `fourierSparsity_le_of_disjFam`,
  `fourierSparsity_isDsop`, `fourierSparsity_trace_le`, `fourierSparsity_clauseInd`.
- 4 `example` por `decide` sobre `fourierSparsity` (cubos y cláusulas de `n = 2, 3`).

### Cifras de la ronda 13 (verificadas)

- `lake build`: exit 0, **39 jobs**; 18 módulos, **7646** líneas de Lean, todos `import Init`
  o cadena desde él (sin Mathlib).
- `check_axioms.lean`: **338** `#print` (320 con `[propext, Classical.choice, Quot.sound]`,
  18 sin axiomas); ninguna con `sorryAx`; ningún `sorry` en el código.
- P9.3 y P9.4 retirados del plan por decisión del investigador (ronda 10).
- Verificación computacional de `CubeDiff` (ronda 5): sigue vigente sin cambios
  (`verify/verify_cubediff.lean`, 0 fallos).

---

## 7. Riesgos y bloqueos

- **Mathlib sin red** (bloqueo principal): análisis real, medida, geometría convexa e
  integrales de la Fase F11/F12 no son abordables en Lean core en un plazo razonable.
  Desbloqueo: red + `lake exe cache get` (o vendorizar las 8 dependencias git).
- **Teoría de la complejidad**: con `Complexity.lean` (ronda 12) el modelo de computación
  ya está: clases P/NP/coNP, reducciones, `P ⊆ NP`, `P ⊆ coNP`. Lo que falta ya no es
  «modelo» sino trabajo: **P14.3** (codificación de instancias), **P14.4** (Cook–Levin)
  y, con ellos, las clasificaciones de completez (P14.5). Sin Cook–Levin, los enunciados
  condicionales se pueden probar con la hipótesis de completez como premisa.
  Nota [METAFORMAL]: el «bloqueo por modelo de complejidad» de las rondas 6–11 **no era
  censura ni un límite de permisos**: era que «es coNP-completo» es un teorema *sobre un
  modelo de computación* que no estaba definido; ahora lo está.
- **Reales y probabilidad** (HESS score con pesos, continuous epistemic geometry, GET paridad).
  Se evitará ℝ en lo posible usando `Int`/`Rat` en los teoremas discretos; lo demás espera Mathlib.
- **Estudio empírico HESS** y **auditoría PQC**: [VERIFICADO-COMPUTACIONAL]; no son teoremas
  y no se formalizan como tales (solo las partes estructurales).
- **Costo de la fase F11 (GET)**: la ley del ancho medio tiene pruebas heredadas (TEN) con
  geometría de dimensión infinita; su formalización completa es la tarea más grande del plan.
