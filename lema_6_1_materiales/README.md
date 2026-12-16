# Materiales: selección de niveles de norma en el lema de pesos comunes de Zhang

Material reproducible del artículo [Cubrimiento disjunto en el lema de pesos comunes de
Zhang](../Cubrimiento_Disjunto_Lema_6_1_Riveros.pdf) · [English mirror](../Disjoint_Cover_Lemma_6_1_Riveros.pdf).

<i>Reproducible material of the paper on norm-level selection in Zhang's common-weights
lemma (Spanish edition and English mirror).</i>

Todo cálculo es exacto (enteros o `Fraction`) o eliminación modular seguida de
reconstrucción y verificación. No se usa aritmética de punto flotante en ninguna
verificación. Determinista, sin semillas. Entorno: Python 3.14.10 (`numpy` sólo en
`levels2.py`).

## Scripts y salidas / Scripts and outputs

| script | qué verifica / hace | salida | resultados del artículo |
|---|---|---|---|
| `formal_facts.py` | Lema del ideal (`L_B = (i-A) Z[i]`, homomorfismo `i -> A`); radio de cobertura discreto `M(A)`; algoritmo voraz; conteos `G(J)` | `formal_facts_out.txt` | Lema 4.1, Lema 5.2, Lema 5.5, R3 |
| `levels.py` | rango de `{a_j}` sobre las clases, número de órbitas de `U={1,A,-1,-A}`, saturación `J_sat`, `J_lin(A,h)` para `h=1..3` | `levels_out.txt` | Lema 5.2 (órbitas), Conjetura 6.1, R3, R4 |
| `levels2.py` | escala en `h` con `numpy` y compresión por órbitas: `A=2`, `h<=5`; `A=4`, `h<=4` | `levels2_out.txt` | R4 |
| `three_tiers.py` | umbrales `J_Q` (racional) y `J_Z` (entero, vía HNF); separación de los tres niveles | `three_tiers_out.txt` | R2, Definición 5.6 |
| `cover_check.py` | cubrimiento disjunto con pesos 0/1 y verificación en `Z` sobre todas las clases | `cover_out.txt` | R1 |
| `shell_cover.py` | cubrimiento disjunto frente a soporte lineal, en `Q` exacto | `shell_cover_out.txt` | R1, R5 |
| `shell_scale.py` | `J_lin(A,1)` hasta `A=64` y `J_lin(A,2)` hasta `A=8` | `shell_scale_out_h1.txt`, `shell_scale_out_h2.txt` | R1, R3 |
| `exact_weights.py` | pesos exactos con `Fraction`; verificación de la identidad; `N_f` y la constante | `exact_weights_out.txt` | R5, Teorema 7.4 |
| `h2_weights.py` | pesos racionales en `h=2`, `A=6,8` por CRT + Euclides extendido | `h2_weights_out.txt` | R2 |
| `n2_sieve.py` | criba de sumas de dos cuadrados `N2(J)`; umbral `J*(A)` y `J*/B` (hasta `A=1000`); predice `J*/B ~ sqrt(ln B)/(4 K0)` | `n2_sieve_out.txt` | Proposición 5.9, Conjetura 7.6 |
| `conjetura_75.py` | modos `chico` (`J_Q(A,1)` para `A<=24`), `obstruccion` (`N2((A-2)^2)` frente a `m`, refutación de la saturación) y `grande A0 A1` (`J_Q`, `J*`, `J_Q/J*`, reanudable) | `conjetura_75_chico.txt`, `conjetura_75_obstruccion.txt`, `conjetura_75_grande.txt` | R3, Proposición 5.9, Corolario 5.10, Conjetura 7.6 |

`verificacion_modelo_zhang/` contiene la verificación previa del modelo de Zhang
(Ejemplo 3.3, identidades (3.2)–(3.4), Lema 4.1, Ejemplos 6.2 y 7.1, constantes (4.1) y
el algoritmo completo en 154 instancias); ver su propio `README.md`.

## Cómo se ejecuta / How to run

```bash
python -X utf8 formal_facts.py
python -X utf8 levels.py
python -X utf8 levels2.py
python -X utf8 three_tiers.py
python -X utf8 cover_check.py
python -X utf8 shell_cover.py
python -X utf8 shell_scale.py h1
python -X utf8 shell_scale.py h2
python -X utf8 exact_weights.py
python -X utf8 h2_weights.py
python -X utf8 n2_sieve.py                  # N2(J), J*(A), J*/B   (criba, N=2e6)
python -X utf8 conjetura_75.py chico        # J_Q(A,1), A <= 24
python -X utf8 conjetura_75.py obstruccion  # N2((A-2)^2) frente a m
python -X utf8 conjetura_75.py grande 76 112 1.15   # J_Q, J*, J_Q/J* (reanudable)
```

`conjetura_75.py grande` es reanudable: conserva las filas ya escritas del fichero y las
reescribe ordenadas tras cada `A`, de modo que puede ejecutarse en tramos (la tabla
`conjetura_75_grande.txt` se generó en tramos 76–100 y 102–112 por presupuesto de tiempo).

Advertencia: cada script abre su fichero de salida al importarse, de modo que
**importarlo lo trunca**; ejecútese como programa (como arriba), no como módulo.

<i>Warning: each script opens its output file at import time, so **importing it truncates
it**; run it as a program (as above), not as a module.</i>
