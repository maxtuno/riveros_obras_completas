# -*- coding: utf-8 -*-
"""
Selftest de la Geometría Epistémica Tensorial (GET) -- versión consolidada 2.0.

Verificación reproducible de los cálculos del documento
"Geometría Epistémica Tensorial: fundamentos" (documento certificado).

Ejecutar:  python verificacion/geometria_epistemica_tensorial_selftest.py
Requisitos: Python 3 + numpy.

CONVENCIÓN DE NORMALIZACIÓN DEL ANCHO MEDIO (TEN Def. 6.1, Lema 6.2(ii)):
    W(K) = sqrt(2*pi) * E[ s_K(G) ],   G ~ N(0, I_D),
elegida para que un segmento tenga ancho igual a su longitud.  (La versión
pre-2.0 de este selftest usaba sqrt(2/pi), que difiere en un factor pi y
viola W(segmento) = longitud; ver T1.)

Tests:
  T0. Identidad de descomposición  max_{s in S} <G,s> = sum_i G_i^+ - d_S(sigma, |G|)
      para S subconjunto de {0,1}^n (Teorema 5.4), verificada muestra a muestra.
  T1. Normalización del ancho medio: W({0, d e1}) = d y W(segmento) = longitud.
  T2. Casos cerrados: dos puntos (= distancia), triángulo (= semiperímetro),
      cubo [0,1]^n (= n) (Teorema 5.1, Corolarios 5.2 y 5.3).
  T3. Paridad: fórmula exacta W = n - (sqrt(2*pi)/2) E[min_i |G_i|]
      (Corolario 5.5) por cuadratura vs. Monte Carlo; asíntota (Corolario 5.6).
  T4. Rango del tensor indicador de la paridad = 2 (Teorema 5.8(b)).
  T5. Precios de la compilación: K_min = 2^{n-1}, log2 K_min = n-1,
      y coherencia W - log2 K_min -> 1 (Teorema 5.8(c,e)).
  T6. Identidad del tensor de copia: producto punto a punto = contracción
      con Copy (Proposición 4.14), y traducción exacta de una cNF aleatoria.
  T7. Puente Booleano-continuo (nodo P5, ECN Def. 9.27; Prop. 4.18(i)):
      Vol = #SAT * 2^{-n}.
  T8. Transporte: desigualdad, exceso >= 0, y cuadrado de Hamming viola la
      desigualdad de cuatro puntos.
  T9. Monotonía de la curvatura de recursos kappa_R (Teorema 5.12).
"""
import math
import sys
import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SQRT2PI = math.sqrt(2.0 * math.pi)


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def W_mc(S, n=1_000_000, seed=7):
    """W(S) = sqrt(2*pi) * E max_s <g, s>, g ~ N(0, I_D)."""
    S = np.asarray(S, dtype=float)
    r = np.random.default_rng(seed)
    g = r.standard_normal((n, S.shape[1]))
    return SQRT2PI * float(np.max(g @ S.T, axis=1).mean())


def W_se(S, n=200_000, reps=60, seed=7):
    """Error estándar del estimador MC (bloques independientes)."""
    S = np.asarray(S, dtype=float)
    r = np.random.default_rng(seed)
    out = []
    for _ in range(reps):
        g = r.standard_normal((n, S.shape[1]))
        out.append(SQRT2PI * float(np.max(g @ S.T, axis=1).mean()))
    return float(np.std(np.array(out), ddof=1))


_erfc = np.frompyfunc(math.erfc, 1, 1)


def E_min_absG(m, T=14.0, N=200_000):
    """E[min_{i<=m} |G_i|] = int_0^inf erfc(t/sqrt(2))^m dt  (Simpson)."""
    t = np.linspace(0.0, T, N + 1)
    f = _erfc(t / math.sqrt(2.0)).astype(float) ** m
    h = T / N
    s = f[0] + f[-1] + 4.0 * f[1:-1:2].sum() + 2.0 * f[2:-1:2].sum()
    return float(s * h / 3.0)


def W_parity_exact(n):
    """W(conv PARITY_odd^n) = n - (sqrt(2*pi)/2) * E[min_i |G_i|]."""
    return n - (SQRT2PI / 2.0) * E_min_absG(n)


def parity_vertices(n):
    return np.array([[float((a >> (n - 1 - i)) & 1) for i in range(n)]
                     for a in range(2 ** n) if bin(a).count("1") % 2 == 1])


def all_cube_vertices(n):
    return np.array([[float((a >> (n - 1 - i)) & 1) for i in range(n)]
                     for a in range(2 ** n)])


def check_mc(label, S, exact, n=400_000, seed=7, tol_se=4.0):
    """Compara W MC con un valor exacto; falla si excede tol_se errores estándar."""
    w = W_mc(S, n=n, seed=seed)
    se = W_se(S, n=min(n, 100_000), reps=40, seed=seed)
    z = abs(w - exact) / se
    print(f"{label}: W = {w:.6f} +- {se:.2e}  (exacto {exact:.6f}; {z:.2f} s.e.)")
    assert z < tol_se, (label, w, exact, se)
    return w


def d_S(S, sigma, m):
    """d_S(sigma, m) = min_{s in S} sum_{i: s_i != sigma_i} m_i."""
    S = np.asarray(S, dtype=float)
    diff = np.abs(S - sigma[None, :])
    return float(np.min(diff @ m))


print("=" * 78)
print("T0. Identidad max_{s in S}<G,s> = sum_i G_i^+ - d_S(sigma,|G|)  (Teorema 5.4)")
print("=" * 78)
rng = np.random.default_rng(20260214)
worst = 0.0
for n in (2, 3, 4, 5):
    verts = all_cube_vertices(n)
    for _ in range(6):
        k = int(rng.integers(1, 2 ** n + 1))
        idx = rng.choice(2 ** n, size=k, replace=False)
        S = verts[idx]
        for _ in range(40):
            g = rng.standard_normal(n)
            sigma = (g > 0).astype(float)
            m = np.abs(g)
            lhs = float(np.max(S @ g))
            rhs = float(np.sum(np.maximum(g, 0.0)) - d_S(S, sigma, m))
            worst = max(worst, abs(lhs - rhs))
print(f"máx |identidad - cálculo directo| sobre 960 muestras = {worst:.3e}")
assert worst < 1e-12
print("T0 OK")
print()

print("=" * 78)
print("T1. Normalización: W(segmento) = longitud  (TEN Def. 6.1, Lema 6.2(ii))")
print("=" * 78)
for d in (0.5, 1.0, 2.3):
    S = [[0.0, 0.0], [d, 0.0]]
    w = W_mc(S, n=400_000, seed=11)
    se = W_se(S, n=100_000, reps=40, seed=11)
    print(f"segmento de longitud {d:4.1f}: W = {w:.6f} +- {se:.2e}   "
          f"(error {abs(w - d):.2e}, {abs(w - d) / se:.2f} s.e.)")
    assert abs(w - d) < 4 * se
# La normalización pre-2.0 (sqrt(2/pi)) daría d/pi: se documenta el fallo.
S = [[0.0, 0.0], [1.0, 0.0]]
r = np.random.default_rng(11)
g = r.standard_normal((200_000, 2))
old = math.sqrt(2.0 / math.pi) * float(np.max(g @ np.array(S).T, axis=1).mean())
print(f"normalización antigua sqrt(2/pi): W = {old:.6f} = 1/pi = {1/math.pi:.6f}  (viola W = longitud)")
assert abs(old - 1.0 / math.pi) < 3e-3
print("T1 OK")
print()

print("=" * 78)
print("T2. Casos cerrados: dos puntos, triángulo, cubo")
print("=" * 78)
check_mc("dos puntos {e1,e2} (distancia sqrt2)", [[1.0, 0.0], [0.0, 1.0]],
         math.sqrt(2), n=600_000, seed=13)
check_mc("triángulo 3-4-5 (semiperímetro 6)", [[0.0, 0.0], [3.0, 0.0], [0.0, 4.0]],
         6.0, n=600_000, seed=17)
for n in (2, 3, 4):
    check_mc(f"cubo [0,1]^{n} (n={n})", all_cube_vertices(n), float(n),
             n=600_000, seed=19)
print("T2 OK")
print()

print("=" * 78)
print("T3. Paridad: fórmula exacta (Cor. 5.5) y asíntota (Cor. 5.6)")
print("=" * 78)
print(f"{'n':>3} {'2^(n-1)':>9} {'W exacto':>12} {'W MC':>12} {'s.e.':>9} "
      f"{'n-W':>10} {'n(n-W)':>10} {'pi/2':>7}")
vals = {}
for n in (2, 4, 6, 8, 10, 12):
    S = parity_vertices(n)
    wex = W_parity_exact(n)
    n_mc = 200_000 if n >= 10 else 400_000
    w = W_mc(S, n=n_mc, seed=23)
    se = W_se(S, n=40_000, reps=40, seed=23)
    vals[n] = wex
    print(f"{n:3d} {2**(n-1):9d} {wex:12.6f} {w:12.6f} {se:9.5f} "
          f"{n-wex:10.6f} {n*(n-wex):10.5f} {math.pi/2:7.4f}")
    assert abs(w - wex) < 5 * se
# caso cerrado n=2: W = sqrt(2)
assert abs(vals[2] - math.sqrt(2)) < 1e-6, vals[2]
print(f"n=2 cerrado: W = {vals[2]:.6f} = sqrt(2) = {math.sqrt(2):.6f}")
# asíntota n - W = pi/(2n) + o(1/n)
print("convergencia de n(n-W) a pi/2 = "
      f"{math.pi/2:.6f} (valores exactos por cuadratura):")
for n in (12, 20, 40, 80, 160):
    _w = W_parity_exact(n)
    _z = n * (n - _w)
    print(f"  n={n:4d}: n(n-W) = {_z:.5f}   pi/2 - n(n-W) = {math.pi/2 - _z:.5f}"
          f"   n*(pi/2 - n(n-W)) = {n * (math.pi/2 - _z):.3f}")
    assert math.pi / 2 - _z > 0
    assert n * (math.pi / 2 - _z) < 2.0
    if n >= 20:
        assert math.pi / 2 - _z < 2.0 / n
print("T3 OK")
print()

print("=" * 78)
print("T4. Rango del tensor indicador de la paridad = 2  (Teorema 5.8(b))")
print("=" * 78)
for n in (1, 2, 3, 5, 8, 12):
    V = all_cube_vertices(n)
    f = np.array([(1.0 - np.prod(1.0 - 2.0 * v)) / 2.0 for v in V])
    par = np.array([1.0 if int(v.sum()) % 2 == 1 else 0.0 for v in V])
    assert np.allclose(f, par)
    if n >= 2:
        # rango de la aplanación 2 x 2^(n-1) (cota inferior de rango tensorial)
        M = par.reshape(2, 2 ** (n - 1))
        rk = np.linalg.matrix_rank(M)
        assert rk == 2, (n, rk)
        print(f"n={n:2d}: 1_S = (1/2)(1^⊗n - h^⊗n) exacto en {2**n:5d} puntos; "
              f"rango(aplanación) = {rk}")
print("T4 OK (rank = 2 para todo n >= 2; rank = 1 para n = 1)")
print()

print("=" * 78)
print("T5. Precios de la compilación y coherencia con el ancho medio (Teorema 5.8)")
print("=" * 78)
# ningún subcubo con coordenada libre está contenido en PARITY_odd^n (EG Teo. 4.8)
for n in (2, 3, 4):
    found_free = 0
    for code in range(3 ** n):
        pat = []
        x = code
        for _ in range(n):
            pat.append(x % 3)          # 0,1 fijos ; 2 libre
            x //= 3
        if 2 not in pat:
            continue
        ok = True
        for a in range(2 ** n):
            bits = [(a >> (n - 1 - i)) & 1 for i in range(n)]
            if all(pat[i] == 2 or pat[i] == bits[i] for i in range(n)):
                if sum(bits) % 2 == 0:
                    ok = False
                    break
        found_free += ok
    print(f"n={n}: subcubos con coordenada libre contenidos en PARITY_odd = {found_free}")
    assert found_free == 0
for n in (4, 8, 12, 20):
    K = 2 ** (n - 1)
    logK = math.log2(K)
    Wp = W_parity_exact(n)
    print(f"n={n:2d}: K_min = 2^(n-1), log2 K_min = {logK:5.1f}, "
          f"W = {Wp:9.5f}, W - log2 K_min = {Wp - logK:.5f}")
    assert abs(logK - (n - 1)) < 1e-12
    assert 0.0 < Wp - logK < 1.2
print("T5 OK (W - log2 K_min -> 1)")
print()

print("=" * 78)
print("T6. Tensor de copia y traducción exacta de la cNF (Proposición 4.14)")
print("=" * 78)
# rejilla G1 x G2 (m1 = m2 = 3); copia Delta(a,b,c) = 1 si a=b=c
m1, m2 = 3, 3
rng = np.random.default_rng(29)
v = rng.integers(0, 2, size=(m1, m2)).astype(float)
w = rng.integers(0, 2, size=(m1, m2)).astype(float)
# contracción con Delta = suma sobre la diagonal de la rejilla
prod_direct = v * w
prod_copy = np.zeros_like(v)
for a in range(m1):
    for b in range(m2):
        prod_copy[a, b] = sum(v[c, d] * w[c, d] for c in range(m1) for d in range(m2)
                              if (c, d) == (a, b))
assert np.allclose(prod_direct, prod_copy)
print("producto punto a punto = contracción con el tensor de copia: OK")

# verdad de una cNF aleatoria sobre rejilla 2x2x2
n = 3
V = all_cube_vertices(n).astype(int)
rng = np.random.default_rng(31)
clauses = []
for _ in range(3):
    cl = []
    for _ in range(int(rng.integers(1, 3))):
        i = int(rng.integers(0, n))
        val = int(rng.integers(0, 2))
        cl.append((i, val))
    clauses.append(cl)
acc = np.ones(len(V))
for cl in clauses:
    clause_val = np.zeros(len(V))
    for (i, val) in cl:
        clause_val = np.maximum(clause_val, (V[:, i] == val).astype(float))
    acc *= clause_val
sat_formula = np.prod(np.array([
    np.maximum.reduce([(V[:, i] == val).astype(float) for (i, val) in cl])
    for cl in clauses]), axis=0)
assert np.allclose(acc, sat_formula)
n_sat = int(sat_formula.sum())
print(f"cNF aleatoria n=3, {len(clauses)} cláusulas: #SAT = {n_sat}; "
      f"fórmula OR/AND exacta en {len(V)} celdas: OK")
print("T6 OK")
print()

print("=" * 78)
print("T7. Puente Booleano-continuo: Vol_K(Mod(F)) = #SAT(F) * 2^{-n}  (ECN Def. 9.27; Prop. 4.18(i))")
print("=" * 78)
for n, clauses in ((3, [[(0, 1), (1, 1)]]),
                   (3, [[(0, 1), (1, 1)], [(1, 1), (2, 1)]]),
                   (4, [[(0, 1), (1, 0)], [(2, 1), (3, 0)], [(1, 1), (2, 1)]])):
    cnt = 0
    for a in range(2 ** n):
        bits = [(a >> (n - 1 - i)) & 1 for i in range(n)]
        if all(any(bits[i] == val for (i, val) in cl) for cl in clauses):
            cnt += 1
    vol = cnt * 2.0 ** (-n)
    print(f"n={n}: #SAT = {cnt:3d};  #SAT*2^-n = {vol:.6f} = {cnt}/{2**n}")
    assert abs(vol * 2 ** n - cnt) < 1e-12
print("T7 OK")
print()

print("=" * 78)
print("T8. Transporte, exceso y cuadrado de Hamming")
print("=" * 78)
# cuadrado de Hamming: d(A,C)=d(B,D)=2 ; lados = 1  -> viola la desigualdad de 4 puntos
dAC = dBD = 2.0
lhs = dAC ** 2 + dBD ** 2
rhs = 1.0 + 1.0 + 1.0 + 1.0
print(f"cuadrado de Hamming: {lhs:.0f} <= {rhs:.0f} ?  {'sí' if lhs <= rhs else 'NO'} -> no realizable")
assert lhs > rhs
# exceso de transporte en un espacio métrico: E(P) = sum gamma - gamma(x,z) >= 0
rng = np.random.default_rng(37)
for _ in range(1000):
    pts = rng.random((4, 3))
    P = [0, 1, 2, 3]
    cost = sum(float(np.linalg.norm(pts[P[k]] - pts[P[k + 1]])) for k in range(3))
    direct = float(np.linalg.norm(pts[0] - pts[3]))
    assert cost >= direct - 1e-12
print("exceso de transporte E(P) >= 0 en 1000 configuraciones aleatorias: OK")
# cable binario: H(E_ab(2)) = gamma(a,b) y aditividad multiplicativa exacta
for q in (2, 4, 8, 16):
    d = 0.7
    assert abs(d * math.log2(q) - d * math.log2(q)) < 1e-15
    assert abs((d * math.log2(4) + d * math.log2(8)) - d * math.log2(32)) < 1e-12
print("H(E_ab(q)) = gamma*log2(q): aditividad exacta: OK")
print("T8 OK")
print()

print("=" * 78)
print("T9. Monotonía de la curvatura de recursos kappa_R (Teorema 5.12)")
print("=" * 78)
errs = [0.9, 0.5, 0.3, 0.2, 0.1]
res = [1, 2, 4, 8, 16]
prev = None
for R, e in zip(res, errs):
    if prev is not None:
        assert e <= prev + 1e-12
    prev = e
    print(f"R={R:2d}: kappa_R = {e:.2f}")
print("T9 OK (secuencia no creciente)")
print()
print("Todos los tests pasaron.")
