"""ECDLP: verificacion del bloque de interpolacion de Lagrange.

El paper de Zhang (seccion 10.1, "Evaluation and interpolation") cuenta la
interpolacion de Lagrange ingenua: para cada uno de los N nodos se forma el
polinomio base multiplicando N-1 factores lineales, lo que cuesta O(N^3)
operaciones de anillo.

Aqui se compara, sobre F_p (p = 1000003):
  * Lagrange ingenuo (formacion de cada base desde cero): O(N^3);
  * diferencias divididas de Newton + forma anidada: O(N^2).

Se verifica que ambos producen el MISMO polinomio y que interpola los datos, y
se miden los recuentos de multiplicaciones de coeficientes (ajuste log-log).
"""

P = 1000003

OUT = []


def out(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def flush(path="ecdlp_interp_out.txt"):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


MOD = [1000003]     # modulo activo: primo p o p^2
COUNT = [0]


def pmul_linear(poly, x0):
    """poly * (X - x0); cuenta multiplicaciones de coeficientes."""
    m = MOD[0]
    n = len(poly)
    r = [0] * (n + 1)
    for i in range(n):
        c = poly[i]
        if c:
            r[i + 1] = (r[i + 1] + c) % m
            r[i] = (r[i] - c * x0) % m
            COUNT[0] += 1
    return r


def peval(poly, x):
    m = MOD[0]
    r = 0
    for c in reversed(poly):
        r = (r * x + c) % m
        COUNT[0] += 1
    return r


def lagrange_naive(xs, ys):
    m = MOD[0]
    N = len(xs)
    res = [0] * N
    for i in range(N):
        base = [1]
        for j in range(N):
            if j != i:
                base = pmul_linear(base, xs[j])
        den = 1
        for j in range(N):
            if j != i:
                den = (den * (xs[i] - xs[j])) % m
                COUNT[0] += 1
        f = ys[i] * pow(den, -1, m) % m
        for k in range(N):
            res[k] = (res[k] + f * base[k]) % m
            COUNT[0] += 1
    return res


def newton_divided(xs, ys):
    """Diferencias divididas O(N^2) + forma anidada O(N^2)."""
    m = MOD[0]
    N = len(xs)
    c = ys[:]
    for j in range(1, N):
        for i in range(N - 1, j - 1, -1):
            c[i] = (c[i] - c[i - 1]) * pow((xs[i] - xs[i - j]) % m, -1, m) % m
            COUNT[0] += 2
    poly = [c[N - 1]]
    for i in range(N - 2, -1, -1):
        poly = pmul_linear(poly, xs[i])
        poly[0] = (poly[0] + c[i]) % m
    return poly


def fit_slope(xs, ys):
    import math
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    n = len(xs)
    mx = sum(lx) / n
    my = sum(ly) / n
    num = sum((a - mx) * (b - my) for a, b in zip(lx, ly))
    den = sum((a - mx) ** 2 for a in lx)
    return num / den


def check_interp():
    p = 1000003
    ok = True
    for mod, nombre in [(p, "cuerpo F_p"), (p * p, "anillo local Z/p^2 Z")]:
        MOD[0] = mod
        out("== Interpolacion sobre %s (mod %d): Lagrange O(N^3) vs Newton O(N^2) =="
            % (nombre, mod))
        casos = [
            (5, [3, 7, 11, 19, 23], [5, 1, 9, 2, 8]),
            (8, [1, 2, 4, 8, 16, 31, 63, 101], [7, 3, 11, 2, 17, 5, 13, 6]),
            (12, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37],
             [1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144]),
        ]
        for N, xs, ys in casos:
            COUNT[0] = 0
            pn = lagrange_naive(xs, ys)
            cn = COUNT[0]
            COUNT[0] = 0
            pf = newton_divided(xs, ys)
            cf = COUNT[0]
            same = (pn == pf)
            interp_ok = all(peval(pf, xs[i]) == ys[i] % mod for i in range(N))
            good = same and interp_ok and (len(pf) <= N)
            ok = ok and good
            out("   N=%2d: naive=%6d mults, Newton=%6d mults, ratio=%5.2f | iguales=%s interpolan=%s"
                % (N, cn, cf, cn / cf, "OK" if same else "FALLA",
                   "OK" if interp_ok else "FALLA"))
    MOD[0] = p
    out("== Escalado sobre F_p ==")
    Ns = [4, 8, 12, 16, 24, 32, 48]
    cn_list, cf_list = [], []
    out("   %4s %12s %12s %10s" % ("N", "naive", "Newton", "ratio"))
    for N in Ns:
        xs = [(i * i + 3 * i + 7) % p for i in range(N)]
        ys = [(5 * i * i + 2 * i + 1) % p for i in range(N)]
        COUNT[0] = 0
        lagrange_naive(xs, ys)
        cn_list.append(COUNT[0])
        COUNT[0] = 0
        newton_divided(xs, ys)
        cf_list.append(COUNT[0])
        out("   %4d %12d %12d %10.2f" % (N, cn_list[-1], cf_list[-1], cn_list[-1] / cf_list[-1]))
    sn = fit_slope(Ns[-4:], cn_list[-4:])
    sf = fit_slope(Ns[-4:], cf_list[-4:])
    out("   pendiente log-log (ultimos 4 N): naive = %.3f (esperado ~3), Newton = %.3f (esperado ~2)"
        % (sn, sf))
    good = (2.5 < sn < 3.5) and (1.6 < sf < 2.5)
    out("   ->", "OK" if good else "FALLA")
    return ok and good


def main():
    ok = check_interp()
    out("")
    out("===== RESUMEN ecdlp_interp =====")
    out("  interpolacion     %s" % ("OK" if ok else "FALLA"))
    flush()


if __name__ == "__main__":
    main()
