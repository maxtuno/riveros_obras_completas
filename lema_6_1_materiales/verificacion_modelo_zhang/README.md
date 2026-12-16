# Revisión de `docs/paper.pdf` (Zhang, *Elliptic Curve Discrete Logarithms in L[1/2] Time*, 16-12-2026)

Implementación, verificación exacta y análisis de mejora de constante.

Ficheros:

| fichero | contenido |
| --- | --- |
| `ecfp.py` | aritmética exacta en \(\mathbb{F}_p\), curvas de Weierstrass largas (1.1) |
| `nets.py` | redes elípticas: (3.2) determinante confluente, \(P_j\), (3.5) \(X_v\), (3.6) \(C_{b,v}\), (3.9) \(\Omega\), §4.3 duplicación memoizada, cadena base-\(Y\) |
| `verify_core.py` | Ejemplo 3.3 + identidades (3.2), (3.3), (3.4) en rango 1 y 2 |
| `verify_paper.py` | (4.1), optimización de constante, Lema 4.1, Ejemplo 6.2, Lema 6.1, Ejemplo 7.1, tabla de cruce |
| `algorithm.py` | algoritmo completo: esferas (§4.2), Pohlig–Hellman 2-primario (§4.1), CRT |
| `test_solver.py`, `bench.py`, `bench_small.py`, `final_numbers.py` | validación y medición |

Ejecutar: `python -X utf8 verify_core.py`, `verify_paper.py`, `bench_small.py 60`, `final_numbers.py 55`.

---

## 1. Qué hace el paper

Reduce el ECDLP a evaluar sumas de pesos \(\Omega(v)\) (Prop. 3.2) soportados exactamente en las
soluciones, sobre esferas \(\{x \in \mathbb{Z}^{k_0} : \|x\|_2^2 = J\}\) (4.2), y evalúa esas sumas
sin enumerarlas mediante una degeneración nodal común (Sección 5), pesos racionales comunes
(Lema 6.1), interpolación en nodos unidad (Sección 7) y sumas gaussianas de retículo
(Teorema 9.1 + Apéndice A). El coste en cinta única es

$$T \le D_* Y^{10} + Y^6 n^{d/2}, \qquad D_* = 2^{O(\sqrt n)}, \quad \log_2 Y \to X_n/\alpha,$$

y por tanto \(\log_2 T \le \max(10/\alpha,\; 6/\alpha + \alpha/2)\,X_n\), minimizado en
\(\alpha=\sqrt{12}\) con valor \(\sqrt{12}\).

## 2. Verificado exactamente [DEMOSTRADO computacionalmente]

Todo esto es aritmética finita exacta reproducible con los scripts.

1. **Ejemplo 3.3 del paper (tabla completa).** \(E: y^2 = x^3+x+1\) sobre \(\mathbb{F}_{13}\),
   \(P=(4,2)\), \(\mathrm{ord}(P)=9\), cadena \(A=(0,1,4,9)\), \(b=(1,3,5)\):
   `(i=0: 4,12,7→Ω=10) (i=1: 12,9,5→0) (i=8: 9,4,0→0) (i=9: 12,10,8→4)`: **coincide dígito a dígito**.
   *Nota de erratum*: las tres primeras columnas de esa tabla **no** son \(C_{b,v}\), son los
   **sumandos de (3.9)**; \(C_{1,v}=1\) siempre, así que la tabla nunca podría ser \(C_{b,v}\).
2. **(3.2) reproduce los polinomios de división.** \(W_{(n)} = \psi_n(P)\) para \(1\le n<r\)
   en tres curvas (\(p=13,97,101\), incluyendo \(a_1\ne0\)); \(W_0=0\), \(W_{-v}=-W_v\).
3. **(3.3) y (3.4)** verificadas en rango 1 y rango 2 sobre \((P,Q)\) (147 ternas cíclicas, 0 fallos).
4. **Rango 2:** ceros de \(W_{(i,-1)}\) exactamente en \(i \equiv \log_P Q \pmod{\mathrm{ord}(P)}\)
   (\(\{3,12,21\}\) para \(Q=3P\) en el ejemplo del paper).
5. **Lema 4.1**: \(\|x+u\|^2-\|x\|^2 \ge 2\) y unicidad del representante balanceado,
   barrido completo para \(B\in\{5,17\}\), \(k_0\in\{2,3\}\) (mínimo observado = 2).
6. **Ejemplo 6.2** exacto: \(H_2=\lfloor 2\cdot 20^2/12\rfloor=66\),
   \((a_0,a_2,a_{66})=(1,0,0)\) en \(z=0\) y \((0,1,48)\) en las otras 24 clases,
   \(\sum_j c_j a_j(z)=1\) con \(c=(1,-15,1/3)\).
7. **Lema 6.1** por álgebra lineal exacta sobre \(\mathbb{Q}\): sistema consistente para
   \((A,h)=(2,1),(2,2),(4,1)\) (p. ej. \(A=2,h=2\): \(c_0=c_2=1\), solución básica).
8. **Ejemplo 7.1** en sus tres aserciones (pesos limpiados \(3,-45,1\); \(3+t^{K+1}\not\equiv0 \bmod 3\)
   en \(t=1\); lifts \(1,3\) en \(\mathbb{Z}/4\)).
9. **Constantes (4.1)**: para \(n=4,\dots,4096\) se cumplen \(B\) impar, \(B^a>2^n\),
   \(Y^d\ge B^a\), \(gd\le a+d\). \(\log_2Y/\sqrt{n\log_2 n}\to 1/\sqrt{12}\).
10. **Algoritmo completo** (esferas + PH + CRT) frente a fuerza bruta:
    **154 instancias, 0 fallos**, \(p\in\{101,251,503,1009\}\); más 9 instancias con
    \(p\in\{1009,2017,4001\}\) validando las ramas de orden y de logaritmo por separado.

## 3. Implementación

`algorithm.py::SphereSolver` implementa §3–§4 íntegro (esferas, cadena base-\(Y\), (4.3),
extracción de dígitos por subsumas no nulas, ramas de orden y de logaritmo). Las sumas sobre
esferas se evalúan **por enumeración directa exacta**: es la misma sucesión de consultas del
paper, pero de coste exponencial, porque la maquinaria theta/gaussiana (§5–§9, Apéndice A) no se
implementa. Sustituciones declaradas: `#E` y `ord(P)` por enumeración en lugar de Schoof.
Trabajamos con \(p>3\), así que el bloque \(p\)-primario (Semaev) no aparece.

## 4. Mejoras de performance

### 4.1 El término de cinta **no** determina la constante [DEMOSTRADO]

Contabilidad del propio paper, con \(\alpha = d\log_2 n/(2X_n)\):

$$f(\alpha) = \max\Big(\tfrac{c}{\alpha},\; \tfrac{6}{\alpha}+\tfrac{\alpha}{2}\Big).$$

Barrido (script `final_numbers.py`, sección F): para **todo** \(c\le 12\) el mínimo es
\(f=\sqrt{12}\) en \(\alpha=\sqrt{12}\), donde \(c/\alpha \le \sqrt{12}\) es **holgado**
(el paper tiene \(c=10\), i.e. \(2.887<\sqrt{12}\)). Para \(c=13\) el mínimo sube a \(3.475\).

Consecuencia: eliminar el factor \(Y^2\) de acceso a arrays (modelo RAM de palabra, coste 1 por
acceso) **no mejora la constante**; el término \(Y^6n^{d/2}\) es el activo. La única vía real de
mejora es reducir el número de tuplas de frecuencia por nodo (§8.1, Prop. 8.1):

$$Y^2\ \text{nodos}\ \times\ Y^4\ \text{tuplas} = Y^6
\quad\rightsquigarrow\quad
Y^2\times Y^2 = Y^4 \;\Rightarrow\; \min_\alpha\Big(\tfrac{4}{\alpha}+\tfrac{\alpha}{2}\Big)=2\sqrt2\approx2.828 .$$

**[CONJETURA]** Reducir las tuplas de frecuencia de \(Y^4\) a \(Y^2\) bajaría la constante de
\(\sqrt{12}\approx3.464\) a \(2\sqrt2\approx2.828\) (en la misma métrica \(X_n\)). No lo sé
demostrar: las tuplas provienen de \((\prod_i L_i')\) con \(\log_2(\prod_i L_i')\le 2\log_2 Y\),
como indica la propia Prop. 8.1.

### 4.2 Mejoras prácticas implementadas [MODELO, medidas]

En \(p=1009\) (\(n=13\), \(a=4\), \(B=17\), \(Y=17\), \(J^*=256\)), instancia \(\#E=1015\):

| variante | consultas (orden) | consultas (log) |
| --- | --- | --- |
| rango literal del paper (todos \(J\le J^*\), \(A\in[4a,8aB+1]\)) | 408 630 (contado) | — |
| centros acotados a \((0,2M)\), todos los \(J\le J^*\) | 11 333 | 7 458 |
| **+ solo \(J\) realizables por dígitos balanceados** | **406** | **266** |

1. **Restricción de centros** \(C\in(0,2M)\): factor \(\approx36\). Es consecuencia de §4.2
   ("Once a partial product..."), solo que el enunciado del bucle no lo explota.
2. **Restricción de \(J\) a normas de vectores balanceados**: factor \(\approx28\). Si
   \(\|x\|^2=J\) con \(|x_j|\le(B-1)/2\), entonces \(J\) es suma de \(k_0\) cuadrados en
   \(\{0,\dots,((B-1)/2)^2\}\); para \(k_0\) pequeño hay \(\Theta((B/2)^{k_0})\) valores válidos
   frente a \(J^*+1=\Theta(aB^2)\). Es subexponencial en \(O(\sqrt n)\), no cambia el término
   principal.
3. **Cadena y factorización (4.3) + duplicación memoizada** (§4.3): precomputación polinómica;
   en la práctica la memoria de la red (`memo ≈ 3·10^5` entradas) sustituye a \(408\,630\) evaluación
   de \(\Omega\).
4. **Ajustar \(n\) al bloque impar** (\(n'=3+\lceil\log_2 r\rceil\) en lugar de \(n=3+\lceil\log_2 q\rceil\)):
   admisible (basta \(B^{a'} > 2^{n'}\) y \(Y^d\ge B^a\)), útil si \(r\ll q\), **sin efecto**
   en el peor caso \(r\asymp q\); medido: sin cambio en estos tests.

### 4.3 Lo que **no** mejora

- Una sola cinta frente a varias: ya holgado (§4.1).
- Obligar a \(|x_{k_0-1}|\le\sqrt J\) (bucle de recuperación, \(a(2\lfloor\sqrt{J^*}\rfloor+1)\)
  consultas): sigue dentro de \(D_*\).
- Cambiar la base \(B=A_{\mathrm{rad}}^2+1\): es la estructura del Lema 6.1 y del Ejemplo 6.2.

## 5. Preguntas abiertas

1. ¿Se puede bajar de \(Y^4\) las tuplas de frecuencia con otro esquema de damping (p. ej.
   un módulo de Hull–Dobell en vez de \(L_i'=8h(m_i+1)\))? Es el único punto que mueve la constante.
2. ¿El término \(n^{d/2}\) del Teorema 9.1 se puede reducir a \(n^{o(d)}\) con mejor
   extrapolación en \(\epsilon\) (§9.2) o suprimiendo la interpolación en \(t\) (§9.4)?
3. La parte analítica (§5–§9, Apéndice A) queda **fuera** de toda verificación automática
   en este trabajo; solo lo algebraico-finito (§3, §4, Lemas 4.1/6.1, Ejemplos 3.3/6.2/7.1)
   se verificó aquí. El propio paper dice que su Teorema 1.2 no está formalizado de extremo a extremo.
4. Trasladar §3 y el Lema 4.1 a Ariadna (`.th`) es directo: son identidades finitas
   sobre \(\mathbb{F}_p\) ya codificadas en `nets.py`.
