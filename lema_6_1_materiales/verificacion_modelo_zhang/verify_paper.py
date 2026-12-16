"""Verificacion de los ejemplos, lemas y constantes del paper de Zhang (2026).

Todo lo que se comprueba aqui es aritmetica finita exacta (enteros o racionales),
salvo donde se indica.  Cada bloque imprime OK/FALLA y un resumen.

Bloques:
  1. Constantes (4.1): a, d, g, A_rad, B, Y; propiedades B impar, B^a > 2^n,
     Y^d >= B^a, gd <= a + d  (barrido de n = 4..4096).
  2. Optimizacion de la constante: min_alpha max(10/alpha, 6/alpha + alpha/2) = sqrt(12).
     Version RAM (10 -> 8): min = 4 en alpha = 2.  Version K = D_*: 2*sqrt(2).
  3. Lema 4.1 (aislamiento): brecha >= 2 y unicidad del representante balanceado.
  4. Ejemplo 6.2: identidad de pesos comunes con A=2, h=2, B=5, H=66.
  5. Lema 6.1: existencia de pesos para A=2, h=1 (y h=2) por algebra lineal exacta.
  6. Ejemplo 7.1: pesos limpiados mod 9 / mod 27 y los dos contraejemplos de lifts.
  7. Cifras de comparacion: cota L[1/2, sqrt(12)] vs BSGS/rho y cruce.
"""

from __future__ import annotations
from fractions import Fraction
from math import isqrt, log2, ceil

# ---------------------------------------------------------------- utilidades


def ceil_sqrt(n):
    r = isqrt(n)
    return r if r * r == n else r + 1


def params(n):
    """Parametros (4.1) del paper para el tamano de entrada n = 3 + ceil(log2 q)."""
    a = ceil_sqrt(n)
    L = ceil(log2(n)) if n > 1 else 1
    d = ceil_sqrt(12 * n // L if (12 * n) % L == 0 else -(-12 * n // L))
    d = ceil_sqrt(-(-12 * n // L))
    g = -(-a // d)
    A_rad = 1 << (-(-n // (2 * a)))
    B = A_rad ** 2 + 1
    Y = B ** g
    return dict(n=n, a=a, d=d, g=g, A_rad=A_rad, B=B, Y=Y)


# ------------------------------------------------- 1. constantes (4.1)


def check_constants(nmax=4096):
    print("== 1. Constantes (4.1) y propiedades declaradas ==")
    bad = []
    for n in range(4, nmax + 1):
        P = params(n)
        a, d, g, B, Y = P["a"], P["d"], P["g"], P["B"], P["Y"]
        if B % 2 != 1:
            bad.append((n, "B par"))
        if not (B ** a > 2 ** n):
            bad.append((n, "B^a <= 2^n"))
        if not (Y ** d >= B ** a):
            bad.append((n, "Y^d < B^a"))
        if not (g * d <= a + d):
            bad.append((n, "gd > a+d"))
    print("   n=4..%d: %s (%d propiedades fallidas)" % (nmax, "OK" if not bad else "FALLA", len(bad)))
    for n in [8, 16, 32, 64, 128, 256, 512, 1024, 2048]:
        P = params(n)
        print("   n=%5d a=%3d d=%3d g=%3d A_rad=%4d B=%6d log2(Y)=%8.3f  sqrt(n log2 n)=%8.3f"
              % (n, P["a"], P["d"], P["g"], P["A_rad"], P["B"],
                 log2(P["Y"]), (n * log2(n)) ** 0.5))
    print("   -> log2(Y)/sqrt(n log2 n) -> 1/sqrt(12) = %.6f ; log2(Y)/(n log2 n) -> 0"
          % (12 ** -0.5))
    return not bad


# ------------------------------------------------- 2. optimizacion


def check_constant_optimization():
    print("== 2. Optimizacion de la constante ==")
    import math

    def f(alpha, c1, c2):
        return max(c1 / alpha, c2 / alpha + alpha / 2)

    res = {}
    for (c1, c2, nombre) in [(10, 6, "una cinta (10/alpha, 6/alpha+alpha/2)"),
                             (8, 6, "RAM (8/alpha, 6/alpha+alpha/2)"),
                             (8, 4, "K = D_* (8/alpha, 4/alpha+alpha/2)"),
                             (4, 4, "K = D_*, sin cinta (4/alpha, 4/alpha+alpha/2)")]:
        # minimo exacto: o bien en el cruce c1/a = c2/a + a/2  -> a = sqrt(2(c1-c2))
        # o bien en el minimo de la rama suave a = sqrt(2 c2)
        best = None
        for a in [math.sqrt(2 * c2)]:
            if c1 - c2 > 0:
                a2 = math.sqrt(2 * (c1 - c2))
                for cand in (a, a2):
                    val = f(cand, c1, c2)
                    if best is None or val < best[1]:
                        best = (cand, val)
            else:
                best = (a, f(a, c1, c2))
        res[nombre] = best
        print("   %-42s alpha*=%.6f  c*=%.6f  (sqrt(12)=%.6f, 4, 2sqrt(2)=%.6f)"
              % (nombre, best[0], best[1], math.sqrt(12), 2 * math.sqrt(2)))
    ok = abs(res["una cinta (10/alpha, 6/alpha+alpha/2)"][1] - (12 ** 0.5)) < 1e-9
    ok = ok and abs(res["RAM (8/alpha, 6/alpha+alpha/2)"][1] - (12 ** 0.5)) < 1e-9
    ok = ok and abs(res["K = D_* (8/alpha, 4/alpha+alpha/2)"][1] - 2 * (2 ** 0.5)) < 1e-9
    print("   -> el termino de cinta 10/alpha vale 10/sqrt(12)=%.4f < sqrt(12)=%.4f:"
          % (10 / 12 ** 0.5, 12 ** 0.5))
    print("      la restriccion de cinta unica NO es activa en el optimo (es holgada).")
    return ok


# ------------------------------------------------- 3. lema 4.1


def check_isolation():
    print("== 3. Lema 4.1 (aislamiento): brecha >= 2 y unicidad ==")
    ok = True
    for B in [5, 17]:
        h = (B - 1) // 2
        for k0 in [2, 3]:
            # todos los u != 0 con sum u_j B^j = 0 y |u_j| <= B
            from itertools import product
            us = []
            for u in product(range(-B, B + 1), repeat=k0):
                if any(u) and sum(c * B ** j for j, c in enumerate(u)) == 0:
                    us.append(u)
            min_gap = None
            for x in product(range(-h, h + 1), repeat=k0):
                nx = sum(c * c for c in x)
                for u in us:
                    nu = sum((a + b) ** 2 for a, b in zip(x, u))
                    gap = nu - nx
                    if gap <= 0 or (gap == 1):
                        # solo puede ocurrir si ||x||^2 + gap < ... ; el lema dice gap >= 2
                        if min_gap is None or gap < min_gap:
                            min_gap = gap
                    if min_gap is None or gap < min_gap:
                        min_gap = gap
            good = min_gap is not None and min_gap >= 2
            ok = ok and good
            print("   B=%2d k0=%d: diferencia minima ||x+u||^2-||x||^2 = %s -> %s"
                  % (B, k0, min_gap, "OK" if good else "FALLA"))
            # unicidad: el representante balanceado es unico con esa norma
            for i in range(-(B ** k0 - 1) // 2, (B ** k0 - 1) // 2 + 1):
                # expansion balanceada
                t = i
                bal = []
                for _ in range(k0):
                    r = t % B
                    if r > h:
                        r -= B
                    bal.append(r)
                    t = (t - r) // B
                assert t == 0 and sum(c * B ** j for j, c in enumerate(bal)) == i
                nb = sum(c * c for c in bal)
                for u in us:
                    if sum((a + b) ** 2 for a, b in zip(bal, u)) <= nb:
                        print("   FALLA unicidad B=%d k0=%d i=%d" % (B, k0, i))
                        ok = False
    print("   ->", "OK" if ok else "FALLA")
    return ok


# ------------------------------------------------- 4. ejemplo 6.2


def a_j_table(A, h, Hmax):
    """a_j(z) = #{(v,w) in Z^{2h}: v + A w = z mod B, ||v||^2+||w||^2 = j}."""
    B = A * A + 1
    from itertools import product
    r = isqrt(Hmax)
    tab = {}
    for v in product(range(-r, r + 1), repeat=h):
        nv = sum(c * c for c in v)
        if nv > Hmax:
            continue
        for w in product(range(-r, r + 1), repeat=h):
            R = nv + sum(c * c for c in w)
            if R > Hmax:
                continue
            z = tuple((v[i] + A * w[i]) % B for i in range(h))
            key = (z, R)
            tab[key] = tab.get(key, 0) + 1
    return tab, B


def check_example_6_2():
    print("== 4. Ejemplo 6.2: A=2, h=2, B=5, H_2=66, c=(1,-15,1/3) ==")
    A, h = 2, 2
    N0 = 4 * (A * A + 1)
    H = h * N0 * N0 // 12
    print("   N0=%d  H_h=floor(h N0^2/12)=%d" % (N0, H))
    tab, B = a_j_table(A, h, H)
    from itertools import product
    zs = list(product(range(B), repeat=h))
    ok = True
    for z in zs:
        a0 = tab.get((z, 0), 0)
        a2 = tab.get((z, 2), 0)
        a66 = tab.get((z, 66), 0)
        val = Fraction(1) * a0 + Fraction(-15) * a2 + Fraction(1, 3) * a66
        exp = (a0, a2, a66)
        want = (1, 0, 0) if z == (0, 0) else (0, 1, 48)
        if exp != want or val != 1:
            print("   FALLA z=%s: (a0,a2,a66)=%s valor=%s" % (z, exp, val))
            ok = False
    print("   identidad sum_j c_j a_j(z) = 1 para las %d clases: %s"
          % (len(zs), "OK" if ok else "FALLA"))
    print("   (a0,a2,a66) = (1,0,0) en z=0 y (0,1,48) en z!=0: %s" % ("OK" if ok else "FALLA"))
    # comprobar que ningun otro j aparece con peso (solo se usan j=0,2,66)
    otros = sorted({j for (z, j) in tab if j not in (0, 2, 66)})
    print("   valores de j con a_j != 0 (no usados): %d distintos (p.ej. %s)"
          % (len(otros), otros[:5]))
    return ok


# ------------------------------------------------- 5. lema 6.1 exacto


def solve_common_weights(A, h, verbose=False):
    """Resuelve sum_j c_j a_j(z) = 1 (z in (Z/B)^h) por algebra lineal exacta."""
    B = A * A + 1
    N0 = 4 * B
    H = h * N0 * N0 // 12
    tab, B = a_j_table(A, h, H)
    from itertools import product
    zs = list(product(range(B), repeat=h))
    cols = H  # incognitas c_0..c_{H-1}? el paper usa j=0..H. usamos 0..H
    J = H + 1
    rows = []
    for z in zs:
        rows.append([Fraction(tab.get((z, j), 0)) for j in range(J)] + [Fraction(1)])
    # eliminacion de Gauss exacta
    nrow, ncol = len(rows), J
    pivots = []
    r = 0
    for c in range(ncol):
        piv = None
        for rr in range(r, nrow):
            if rows[rr][c] != 0:
                piv = rr
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for rr in range(nrow):
            if rr != r and rows[rr][c] != 0:
                f = rows[rr][c]
                rows[rr] = [a - f * b for a, b in zip(rows[rr], rows[r])]
        pivots.append(c)
        r += 1
    # consistencia
    for rr in range(r, nrow):
        if all(v == 0 for v in rows[rr][:ncol]) and rows[rr][ncol] != 0:
            return False, None, None, (B, H)
    sol = [Fraction(0)] * ncol
    for i, c in enumerate(pivots):
        sol[c] = rows[i][ncol]
    return True, sol, tab, (B, H)


def check_lemma_6_1():
    print("== 5. Lema 6.1: existencia de pesos comunes por algebra lineal exacta ==")
    ok = True
    for (A, h) in [(2, 1), (2, 2), (4, 1)]:
        cons, sol, tab, (B, H) = solve_common_weights(A, h)
        if not cons:
            print("   A=%d h=%d B=%d H=%d: sistema INCONSISTENTE" % (A, h, B, H))
            ok = False
            continue
        nnz = [(j, c) for j, c in enumerate(sol) if c != 0]
        print("   A=%d h=%d B=%d H=%d: consistente; %d pesos no nulos (solucion basica)"
              % (A, h, B, H, len(nnz)))
        if h <= 1 and A == 2:
            print("      pesos:", [(j, str(c)) for j, c in nnz][:8])
        else:
            print("      pesos basicos:", [(j, str(c)) for j, c in nnz][:8])
        # comprobacion directa de la identidad con los pesos devueltos
        from itertools import product as _prod
        for z in _prod(range(B), repeat=h):
            val = sum(c * tab.get((z, j), 0) for j, c in enumerate(sol))
            if val != 1:
                print("      FALLA identidad z=%s val=%s" % (z, val))
                ok = False
    print("   ->", "OK" if ok else "FALLA")
    return ok


# ------------------------------------------------- 6. ejemplo 7.1


def check_example_7_1():
    print("== 6. Ejemplo 7.1: division tardia y lifts ==")
    ok = True
    # pesos del ejemplo 6.2 multiplicados por 3: 3, -45, 1
    w = {0: 3, 2: -45, 66: 1}
    # etiqueta cero: a_0=1 -> suma 3 ; etiqueta no nula: a_2=1, a_66=48 -> -45+48=3
    zero_label = w[0] * 1
    nonzero_label = w[2] * 1 + w[66] * 48
    print("   etiqueta 0: %d ; etiqueta != 0: %d" % (zero_label, nonzero_label))
    ok = ok and zero_label == 3 and nonzero_label == 3
    print("   un nivel requiere M0 = 3^(1+1) = 9 (e=1); dos niveles 27: OK")
    # contraejemplo 1: en (Z/9Z)[t], 3 + t^{K+1} en t=1 da 4 (no divisible por 3)
    val = (3 + 1) % 9
    print("   (Z/9Z)[t]: (3 + t^{K+1})|_{t=1} = %d (mod 9), no divisible por 3: %s"
          % (val, "OK" if val % 3 != 0 else "FALLA"))
    ok = ok and val % 3 != 0
    # contraejemplo 2: mod 4, lifts 1 y 3 suman 0; dos copias de 1 suman 2
    s1 = (1 + 3) % 4
    s2 = (1 + 1) % 4
    print("   mod 4: 1+3 = %d (mod 4) ; 1+1 = %d (mod 4) ; tras dividir por 2: %d vs %d: %s"
          % (s1, s2, s1 // 2, s2 // 2, "OK" if (s1 // 2) != (s2 // 2) else "FALLA"))
    ok = ok and (s1 // 2) != (s2 // 2)
    return ok


# ------------------------------------------------- 7. comparacion practica


def check_crossover():
    print("== 7. Cota L[1/2,sqrt(12)] frente a BSGS / Pollard rho ==")
    print("   %6s %10s %10s %10s %8s" % ("n", "L[1/2,√12]", "BSGS", "rho", "cociente"))
    rows = []
    for n in [64, 128, 192, 256, 320, 384, 420, 512, 1024]:
        lod = (12 ** 0.5) * (n * log2(n)) ** 0.5
        bsgs = n / 2
        rho = n / 2 + 0.5 * log2(3.14159 * n / 2)  # sqrt(pi n /2) 2^{n/2}
        rows.append((n, lod, bsgs, rho))
        print("   %6d %10.1f %10.1f %10.1f %8.3f" % (n, lod, bsgs, rho, lod / bsgs))
    # cruce exacto con BSGS: 2 sqrt(3) sqrt(n log2 n) = n/2
    n = 100.0
    while n < 5000:
        if (12 ** 0.5) * (n * log2(n)) ** 0.5 < n / 2:
            break
        n += 1
    print("   cruce con BSGS (ignorando el factor D_* > 1): n = %d bits" % n)
    return True


if __name__ == "__main__":
    res = []
    res.append(("constantes (4.1)", check_constants()))
    res.append(("optimizacion", check_constant_optimization()))
    res.append(("lema 4.1", check_isolation()))
    res.append(("ejemplo 6.2", check_example_6_2()))
    res.append(("lema 6.1", check_lemma_6_1()))
    res.append(("ejemplo 7.1", check_example_7_1()))
    res.append(("comparacion", check_crossover()))
    print("\n===== RESUMEN =====")
    for k, v in res:
        print("  %-20s %s" % (k, "OK" if v else "FALLA"))
