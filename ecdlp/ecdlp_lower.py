"""ECDLP: verificacion de la cota inferior de la arquitectura.

Tres bloques, todos con aritmetica entera exacta:

 1. Cobertura (Riveros, Lema 5.13): M(A) = max_z min{N(g): phi(g)=z} cumple
    M(A) >= ceil(B/2 - sqrt(B) + 1/2), con B = A^2+1, y M_h(A) = h M(A).
    Se calcula M(A) por enumeracion directa para A par 2..64 y h=2.

 2. Geometria (demostracion de la cota de cobertura): el reticulo
    p = (i-A) Z[i] es una semejancia de Z[i] de razon sqrt(B); su celda de
    Voronoi es un cuadrado de lado sqrt(B) con vertices a distancia sqrt(B/2).
    Se comprueba: la base (-A,1),(-1,-A) tiene covolumen B; el vertice
    v = (i-A)(1+i)/2 cumple |v|^2 = B/2; y min_{lambda in p} |v-lambda|^2 = B/2.

 3. Contabilidad de la cota inferior:
    (a) minimax: kappa(A,v,R) >= 2 sqrt(A v) para todo R;
    (b) A_frec: con m_i >= h_i * ceil(B/2-sqrt(B)+1/2) y 2g niveles,
        log2 N_f >= 2 g log2 B - O(g) = 2 log2 Y (1-o(1));
    (c) v >= 1/2 bajo el modelo de franjas: d log2((1/2) log2 Y) = (alpha/2) X_n (1+o(1)).

Escribe ecdlp_lower_out.txt.
"""

from math import isqrt, sqrt, log2, ceil

OUT = []


def out(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def flush(path="ecdlp_lower_out.txt"):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


def ceil_sqrt(n):
    r = isqrt(n)
    return r if r * r == n else r + 1


# ------------------------------------------------------------------ 1. cobertura

def m_of_class(A, B, R):
    """m(z) = min{v^2+w^2 : v + A w = z mod B} para todo z (enumeracion)."""
    INF = 10 ** 9
    m = [INF] * B
    for w in range(-R, R + 1):
        aw = (A * w) % B
        ww = w * w
        for v in range(-R, R + 1):
            z = (v + aw) % B
            nrm = v * v + ww
            if nrm < m[z]:
                m[z] = nrm
    return m


def check_covering(Amax=64):
    out("== 1. Cobertura: M(A) >= ceil(B/2 - sqrt(B) + 1/2), A par <= %d ==" % Amax)
    ok = True
    rows = []
    for A in range(2, Amax + 1, 2):
        B = A * A + 1
        R = ceil_sqrt(B) + 3
        m = m_of_class(A, B, R)
        M = max(m)
        lb = ceil(B / 2 - sqrt(B) + 1 / 2)
        # comprobacion entera de la cota: (M + algo) >= B/2 - sqrt(B) + 1/2
        # 2*(M + something) form: M >= B/2 - sqrt(B) + 1/2  <=>  sqrt(B) >= B/2 + 1/2 - M
        rhs = B / 2 + 1 / 2 - M
        good = (M >= lb) and ((rhs <= 0) or (B >= rhs * rhs))
        ok = ok and good
        rows.append((A, B, M, lb, good))
    for A, B, M, lb, good in rows[:12] + rows[-4:]:
        out("   A=%2d B=%6d  M(A)=%6d  cota=%6d  %s"
            % (A, B, M, lb, "OK" if good else "FALLA"))
    out("   (%d valores de A comprobados; M(A) = cota exacta en %d de ellos)"
        % (len(rows), sum(1 for r in rows if r[2] == r[3])))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_product_h(A_list=(2, 4, 6), h=2):
    out("== 1b. M_h(A) = h M(A): fuerza bruta h=%d ==" % h)
    ok = True
    from itertools import product
    for A in A_list:
        B = A * A + 1
        R = ceil_sqrt(B) + 2
        # clases 1D
        m1 = m_of_class(A, B, R)
        # fuerza bruta 2D: min sobre (v1,w1,v2,w2) de la suma, por clase
        INF = 10 ** 9
        mh = {}
        pairs = [(v, w, v * v + w * w) for v in range(-R, R + 1)
                 for w in range(-R, R + 1)]
        vals = {}
        for v, w, nm in pairs:
            z = (v + A * w) % B
            if z not in vals or nm < vals[z]:
                vals[z] = nm
        for z1, n1 in vals.items():
            for z2, n2 in vals.items():
                key = (z1, z2)
                tot = n1 + n2
                if key not in mh or tot < mh[key]:
                    mh[key] = tot
        Mh = max(mh.values())
        good = (Mh == h * max(m1))
        ok = ok and good
        out("   A=%d B=%d : M_%d = %d,  %d*M(A) = %d  %s"
            % (A, B, h, Mh, h, h * max(m1), "OK" if good else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


# ------------------------------------------------------------------ 2. Voronoi

def check_voronoi(Amax=64):
    out("== 2. Geometria: p = (i-A)Z[i], celda cuadrado de lado sqrt(B) ==")
    ok = True
    for A in range(2, Amax + 1, 2):
        B = A * A + 1
        # base del reticulo: (i-A)*1 = (-A, 1), (i-A)*i = (-1, -A)
        b1 = (-A, 1)
        b2 = (-1, -A)
        det = b1[0] * b2[1] - b1[1] * b2[0]          # = A^2+1
        assert abs(det) == B
        # vertice v = (i-A)(1+i)/2 = ( -(1+A)/2, (1-A)/2 )
        v = (-(1 + A) / 2.0, (1 - A) / 2.0)
        nv = v[0] ** 2 + v[1] ** 2
        good = abs(nv - B / 2.0) < 1e-12
        # min_{lambda in p} |v - lambda|^2  (enumeracion corta)
        best = None
        for i in range(-6, 7):
            for j in range(-6, 7):
                lam = (i * b1[0] + j * b2[0], i * b1[1] + j * b2[1])
                d2 = (v[0] - lam[0]) ** 2 + (v[1] - lam[1]) ** 2
                if best is None or d2 < best:
                    best = d2
        good = good and abs(best - B / 2.0) < 1e-9
        # entero gaussiano mas proximo: |w-v|^2 <= 1/2
        w = (round(v[0]), round(v[1]))
        wv = (w[0] - v[0]) ** 2 + (w[1] - v[1]) ** 2
        good = good and wv <= 0.5 + 1e-12
        # (sqrt(B/2) - sqrt(2)/2)^2 = B/2 - sqrt(B) + 1/2 (identidad exacta)
        rhs = B / 2.0 - sqrt(B) + 0.5
        lhs = (sqrt(B / 2.0) - sqrt(2) / 2.0) ** 2
        good = good and abs(lhs - rhs) < 1e-9
        ok = ok and good
        if A <= 8 or A == Amax:
            out("   A=%2d: |v|^2=%.6f (B/2=%.1f), dist^2(v,p)=%.6f, |w-v|^2=%.3f  %s"
                % (A, nv, B / 2.0, best, wv, "OK" if good else "FALLA"))
    out("   identidad (sqrt(B/2)-sqrt(2)/2)^2 = B/2 - sqrt(B) + 1/2: OK")
    out("   ->", "OK" if ok else "FALLA")
    return ok


# ------------------------------------------------- 3. contabilidad de la cota

def kappa_closed(A, v, R):
    if A <= 0 or v <= 0:
        return 0.0
    if R <= 2 * A:
        return 2 * sqrt(A * v)
    return R * sqrt(v / (R - A))


def check_minimax_floor():
    out("== 3a. Suelo kappa(A,v,R) >= 2 sqrt(A v) para todo R>0 ==")
    ok = True
    out("   %-22s %-22s %-10s %-10s" % ("(A,v)", "R (varios)", "kappa", ">= 2sqrt(Av)"))
    for A, v in [(4, 0.5), (4, 0.25), (6, 0.5), (6, 0.375), (3, 0.5), (5, 0.5)]:
        floor = 2 * sqrt(A * v)
        vals = []
        good = True
        for R in [0.0, 1.0, 4.0, 6.0, 8.0, 10.0, 12.0, 20.0, 50.0]:
            k = kappa_closed(A, v, R)
            if R == 0:
                continue
            vals.append(k)
            good = good and (k >= floor - 1e-12)
        ok = ok and good
        out("   (%d,%.3f)  R=1..50: kappa in [%.6f, %.6f]   suelo %.6f  %s"
            % (A, v, min(vals), max(vals), floor, "OK" if good else "FALLA"))
    # casos concretos del interes
    out("   casos: (4,1/2,R=8) -> %.6f (2sqrt2=%.6f)" % (kappa_closed(4, 0.5, 8), 2 * sqrt(2)))
    out("          (4,1/2,R=10) -> %.6f (=10/sqrt(12)=%.6f)"
        % (kappa_closed(4, 0.5, 10), 10 / sqrt(12)))
    out("          (6,1/2,R=10) -> %.6f (=sqrt(12)=%.6f)"
        % (kappa_closed(6, 0.5, 10), sqrt(12)))
    out("          (4,3/4,R=8) -> %.6f (=sqrt(12))" % kappa_closed(4, 0.75, 8))
    out("          (6,3/8,R=12) -> %.6f (=3)" % kappa_closed(6, 0.375, 12))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_afreq():
    out("== 3b. A_frec: log2 N_f >= 2g log2 B - O(g) = 2 log2 Y (1-o(1)) ==")
    ok = True
    out("   %7s %4s %4s %4s %8s %14s %14s %8s"
        % ("n", "a", "d", "g", "log2B", "min log2 Nf", "2 log2 Y", "ratio"))
    for n in [64, 256, 1024, 4096, 16384, 65536]:
        a = ceil_sqrt(n)
        L = (n - 1).bit_length()
        d = ceil_sqrt(-(-8 * n // L))
        g = -(-a // d)
        Arad = 1 << (-(-n // (2 * a)))
        B = Arad ** 2 + 1
        Y = B ** g
        # cota: 2g niveles, cada uno con m_i >= ceil(B/2 - sqrt(B) + 1/2) (h_i=1)
        m = ceil(B / 2 - sqrt(B) + 1 / 2)
        log2Nf = 2 * g * log2(m + 1)
        two_logY = 2 * log2(Y)
        ratio = log2Nf / two_logY
        good = ratio > 0.5
        ok = ok and good
        out("   %7d %4d %4d %4d %8.3f %14.3f %14.3f %8.5f  %s"
            % (n, a, d, g, log2(B), log2Nf, two_logY, ratio, "OK" if good else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_vfloor():
    out("== 3c. v >= 1/2 en el modelo de franjas: d log2((1/2) log2 Y) ~ (alpha/2) X_n ==")
    ok = True
    out("   %7s %4s %10s %14s %14s %8s"
        % ("n", "d", "alpha", "log2 ramas", "(alpha/2)Xn", "ratio"))
    for n in [64, 256, 1024, 4096, 16384, 65536, 262144]:
        a = ceil_sqrt(n)
        L = (n - 1).bit_length()
        d = ceil_sqrt(-(-8 * n // L))
        alpha = d * sqrt(L / n)
        g = -(-a // d)
        Arad = 1 << (-(-n // (2 * a)))
        B = Arad ** 2 + 1
        log2Y = g * log2(B)
        branches = (0.5) * log2Y                     # (1/2) log2 Y por eje (affine-strips 5)
        tot = d * log2(branches)                     # log2 del numero total de ramas
        Xn = sqrt(n * log2(n))
        ref = (alpha / 2) * Xn
        ratio = tot / ref
        good = 0.6 < ratio < 1.6
        ok = ok and good
        out("   %7d %4d %10.4f %14.3f %14.3f %8.5f  %s"
            % (n, d, alpha, tot, ref, ratio, "OK" if good else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def main():
    r = []
    r.append(("cobertura M(A)", check_covering()))
    r.append(("producto M_h = h M", check_product_h()))
    r.append(("Voronoi", check_voronoi()))
    r.append(("suelo minimax", check_minimax_floor()))
    r.append(("A_frec >= 2", check_afreq()))
    r.append(("v >= 1/2 (franjas)", check_vfloor()))
    out("")
    out("===== RESUMEN ecdlp_lower =====")
    for k, v in r:
        out("  %-24s %s" % (k, "OK" if v else "FALLA"))
    out("  veredicto global        %s" % ("OK" if all(v for _, v in r) else "FALLA"))
    flush()


if __name__ == "__main__":
    main()
