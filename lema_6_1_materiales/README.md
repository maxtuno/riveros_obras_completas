# Materiales: selección de niveles de norma en el lema de pesos comunes de Zhang

Material reproducible del artículo [Cubrimiento disjunto en el lema de pesos comunes de
Zhang](../Cubrimiento_Disjunto_Lema_6_1_Riveros.pdf) · [English mirror](../Disjoint_Cover_Lemma_6_1_Riveros.pdf).

<i>Reproducible material of the paper on norm-level selection in Zhang's common-weights
lemma (Spanish edition and English mirror).</i>

Todo cálculo es exacto (enteros o `Fraction`) o eliminación modular seguida de
reconstrucción y verificación. No se usa aritmética de punto flotante en ninguna
verificación. Determinista; el único uso de aleatoriedad (`h2_grande.py`) va con semilla fija y sólo
produce cotas inferiores. Entorno: Python 3.14.10 (`numpy` en los scripts de álgebra
lineal).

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
| `n2_sieve.py` | criba de sumas de dos cuadrados `N2(J)`; umbral `J*(A)` y `J*/B` (hasta `A=1000`); predice `J*/B ~ sqrt(ln B)/(4 K0)` | `n2_sieve_out.txt` | Proposición 5.12, Conjetura 7.9 |
| `conjetura_75.py` | modos `chico` (`J_Q(A,1)` para `A<=24`), `obstruccion` (`N2((A-2)^2)` frente a `m`, refutación de la saturación) y `grande A0 A1` (`J_Q`, `J*`, `J_Q/J*`, reanudable) | `conjetura_75_chico.txt`, `conjetura_75_obstruccion.txt`, `conjetura_75_grande.txt` | R3, Proposición 5.12, Corolario 5.15, Conjetura 7.9 |
| `gen_h1.py` | modos `perfil A [Jmax]` (rango(J), `n_J`, dependencias explícitas), `barrido A0 A1`, `cubierta A0 A1` (`M(A)` frente a `ceil(B/2-sqrt(B)+1/2)`); enumera por órbitas | `gen_h1_perfil24.txt` (A=24), `gen_h1_cubierta.txt` (2..300) | Lema 5.9, Lema 5.13, Corolario 5.14, Conjetura 5.11 |
| `niveles2.py` | `J_Q(A,h)` exacto por la definición literal (conteo por CLASE), columnas por convolución de normas; certificado racional o sistema cuadrado Bareiss; modos `tabla` y `A h [Jmax]` | `niveles2_tabla.txt` | R4 (cuarta ronda), Proposición 5.10 |
| `resumen4.py` | consolida las tablas de la cuarta ronda (T1–T4) | `ronda4_tablas.txt` | R3, R4 |
| `bloques_h1.py` | bloques por `M(O)` (predicción de menos; resultado negativo documentado) | `bloques_h1_out.txt` | — |
| `sol_h1.py` | imprime una solución concreta de `1 = sum c_j a_j` (residuos simétricos) | — | R3 |
| `verify_a1.py` | `M(A)` por fuerza bruta (`2<=A<=300`), órbitas de `U` en `h=1,2`, conteos `N2` | `verify_a1_out.txt` | Lema 5.9, Lema 5.11, Conjetura 5.13 |
| `verify_a2.py` | `A=24`: rango y relación `a_313=a_242+a_288` en las 577 clases; `J_Q(A,1)` con otro primo; obstrucciones módulo 2, 3; `J_Q(A,h)` con `h>=2` | `verify_a2_out.txt` | Corolario 5.14, R3, R4 |
| `verify_a3.py`, `verify_a3b.py` | `J*` por criba, déficit normalizado, algoritmo voraz | `verify_a3_out.txt`, `verify_a3b_out.txt` | R3 |
| `verify_a4.py` | `A=18,22`: `J_Q` y `J_Z`; `A=24`: `rango(J_Q)=125`, `J_sat=484` | `verify_a4_out.txt` | R3, quinta ronda |
| `verify_a5.py A` | `J_Z(A,1)` exacto por HNF entera | `verify_a5_out.txt` | R1, R3 |
| `verify_a6.py` | `J_Z(A,1)` en `J_Q` para `A=26..40` (separación en 32 y 40) | `verify_a6_out.txt` | R3 |
| `verify_a9.py` | `N2(30949)`, `N2(31693)`, las 19 razones `J_Q/J*` | — | Corolario 5.6, R3 |
| `verify_a10.py` | déficit `d(A)=m-rango(J*)` y su proporción | — | quinta ronda |
| `ronda5_h2.py h2 A0 A1` | `J_Q(A,2)` con certificado de solución exacto y certificado dual exacto | `ronda5_h2_out.txt` | R4, quinta ronda |
| `h2_full.py A [Jmax] [P]` | `J_Q(A,2)` exacto en todo el espacio de órbitas, con dos primos | `h2_full_out.txt` | R4 (tabla `A<=16`) |
| `h2_grande.py A` | `J_Q(A,2)` por subconjunto aleatorio de órbitas (cota inferior) | `h2_grande_out.txt` | — |
| `h2_correcto.py` | control de convención (conteo por clase frente a suma por órbita): `J_Q` no cambia | — | sexta ronda |
| `cub01_A2.py` | cubrimientos `{0,1}` con soporte `<= h` en `A=2`, `h<=7` (exhaustivo) | — | R4 |
| `ronda5_c.py` | umbrales de `c` en `b=256` y suelos de la constante | `ronda5_c_out.txt` | Corolario 7.8, §"¿Qué constante?" |
| `ronda5_regimen.py` | régimen de Zhang: `h_i <= 2g+2`, `log2 B` | — | Observación 7.3 |
| `jz82_cota.py` | `J_Z(8,2) >= 102`: solución única con denominador 89 en `J=98..101` | `jz82_cota_out.txt` | R2, sexta ronda |
| `jz_h2_fast.py` | `J_Z(A,2)`: unicidad y denominadores (`A=2,4,6,8`) | `jz_h2_fast_out.txt` | R2 |
| `jz_h2_hnf.py A J0 J1` | `J_Z(6,2)=44` por HNF entera (lento) | `jz_h2_hnf_out.txt` | R2 |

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
python -X utf8 gen_h1.py cubierta 2 300     # M(A) frente a ceil(B/2-sqrt(B)+1/2)
python -X utf8 gen_h1.py perfil 24 400      # rango, n_J, relacion a_313=a_242+a_288
python -X utf8 niveles2.py tabla            # J_Q(A,h) con certificado exacto
python -X utf8 resumen4.py                  # tablas consolidadas (cuarta ronda)
python -X utf8 verify_a1.py                 # M(A) por fuerza bruta, orbitas, N2
python -X utf8 verify_a2.py                 # A=24: rango, relacion, mod p, h>=2
python -X utf8 verify_a3.py                 # J*, deficit, voraz
python -X utf8 verify_a5.py 24              # J_Z(A,1) por HNF entera
python -X utf8 verify_a6.py                 # separacion Z>Q en h=1 (A=26..40)
python -X utf8 ronda5_h2.py h2 2 16 6.0     # J_Q(A,2) con certificados
python -X utf8 h2_full.py 16 1600           # J_Q(A,2) exacto (dos primos)
python -X utf8 cub01_A2.py                  # cubrimientos {0,1}, A=2, h<=7
python -X utf8 ronda5_c.py                  # umbrales de c y suelos
python -X utf8 jz82_cota.py                 # J_Z(8,2) >= 102
```

Los scripts `ronda5_*`, `h2_*`, `verify_a*` con modo `h2` o `A` llevan el argumento en el
propio nombre: véase la cabecera de cada fichero. `jz_h2_hnf.py` es lento (`m=1057` en
`(8,2)`): no hace falta para `J_Z(8,2) >= 102`, que es lo que se cita en el artículo.

`conjetura_75.py grande` es reanudable: conserva las filas ya escritas del fichero y las
reescribe ordenadas tras cada `A`, de modo que puede ejecutarse en tramos (la tabla
`conjetura_75_grande.txt` se generó en tramos 76–100 y 102–112 por presupuesto de tiempo).

Advertencia: cada script abre su fichero de salida al importarse, de modo que
**importarlo lo trunca**; ejecútese como programa (como arriba), no como módulo.

<i>Warning: each script opens its output file at import time, so **importing it truncates
it**; run it as a program (as above), not as a module.</i>
