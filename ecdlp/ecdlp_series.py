"""ECDLP: verificacion del bloque de series implicitos de Zhang (seccion 5.2).

Objetivo: comprobar, sobre el sistema 5x5 exacto de la seccion 5.2 del paper de
Zhang (docs/paper.txt), que

  (1) el metodo "orden a orden con recomputo del residuo" (el del paper, coste
      O(K^4)) y la iteracion de Newton (coste O(K^3)) producen la MISMA serie
      truncada modulo S^{K+1}, tanto sobre el cuerpo F_p como sobre el anillo
      local Z/p^2 Z (el que usa Zhang en la seccion 7.1: unidades = elementos
      con residuo no nulo);

  (2) los recuentos de multiplicaciones de coeficientes escalan como K^4 y K^3
      respectivamente (ajuste log-log);

  (3) el Jacobiano constante J0 coincide con el impreso en la seccion 5.2.
"""

OUT = []


def out(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def flush(path="ecdlp_series_out.txt"):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


# ------------------------------------------------------------ anillo Z/M Z
# MOD es el modulo activo (primo p, o p^2).  Las inversas se calculan con
# pow(a, -1, MOD); en Z/p^2 Z un elemento es invertible sii su residuo mod p
# es no nulo.

MOD = [1000003]
COUNT = [0]        # multiplicaciones de coeficientes acumuladas


def inv(a):
    return pow(a % MOD[0], -1, MOD[0])


def zero(L):
    return [0] * L


def const(c, L):
    v = [0] * L
    v[0] = c % MOD[0]
    return v


def add(a, b, L):
    m = MOD[0]
    return [(a[i] + b[i]) % m for i in range(L)]


def sub(a, b, L):
    m = MOD[0]
    return [(a[i] - b[i]) % m for i in range(L)]


def neg(a, L):
    m = MOD[0]
    return [(-a[i]) % m for i in range(L)]


def smul(a, b, L):
    """Producto truncado a grado < L. Cuenta multiplicaciones de coeficientes."""
    m = MOD[0]
    r = [0] * L
    for i in range(L):
        ai = a[i]
        if ai:
            lim = L - i
            for j in range(lim):
                bj = b[j]
                if bj:
                    r[i + j] += ai * bj
                    COUNT[0] += 1
    return [v % m for v in r]


def sscale(a, c, L):
    m = MOD[0]
    c %= m
    return [(c * a[i]) % m for i in range(L)]


def sinv(a, L):
    """Inversa de una serie con a[0] invertible (recursion O(L^2))."""
    m = MOD[0]
    a0inv = inv(a[0])
    b = [0] * L
    b[0] = a0inv
    for n in range(1, L):
        s = 0
        for k in range(1, n + 1):
            s += a[k] * b[n - k]
            COUNT[0] += 1
        b[n] = (-s * a0inv) % m
    return b


def compose(a, t, L):
    """Composicion a(t(S)) mod S^L por Horner (t[0] = 0). Coste O(L^3)."""
    m = MOD[0]
    res = const(a[L - 1], L)
    for i in range(L - 2, -1, -1):
        res = smul(res, t, L)
        res[0] = (res[0] + a[i]) % m
    return res


def deriv(a, L):
    m = MOD[0]
    r = [0] * L
    for i in range(1, L):
        r[i - 1] = (i * a[i]) % m
    return r


# ---------------------------------------------------- datos del sistema (5.2)

def divisor_sums(j, K):
    m = MOD[0]
    sig = [0] * (K + 1)
    for a in range(1, K + 1):
        aj = pow(a, j, m)
        for t in range(a, K + 1, a):
            sig[t] = (sig[t] + aj) % m
    return sig


def A4_A6(K):
    """Series A4(t) = -5 S3(t), A6(t) = -(5 S3(t) + 7 S5(t))/12, en t."""
    m = MOD[0]
    s3 = divisor_sums(3, K)
    s5 = divisor_sums(5, K)
    inv12 = inv(12)
    A4 = [(-5 * s3[t]) % m for t in range(K)]
    A6 = [(-(5 * s3[t] + 7 * s5[t]) * inv12) % m for t in range(K)]
    A4[0] = 0
    A6[0] = 0
    return A4, A6


def base_series(a1c, a2c, a3c, a4c, a6c, L):
    """a_i(S) segun (5.1)."""
    m = MOD[0]
    a1 = [0] * L
    a1[0] = 1
    if L > 1:
        a1[1] = (a1c - 1) % m
    a2 = [0] * L
    if L > 1:
        a2[1] = a2c % m
    a3 = [0] * L
    if L > 1:
        a3[1] = a3c % m
    a4 = [0] * L
    if L > 1:
        a4[1] = a4c % m
    a6 = [0] * L
    if L > 1:
        a6[1] = 1
    if L > 2:
        a6[2] = (a6c - 1) % m
    return a1, a2, a3, a4, a6


# ------------------------------------------------------------ residuo F(X)

def residual(X, a, A4t, A6t, L):
    """F(X) mod S^L con X = [gamma, w, r, z, t] (series de longitud L)."""
    gam, w, r, z, t = X
    a1, a2, a3, a4, a6 = a
    ones = [0] * L
    ones[0] = 1

    F1 = sub(add(a1, sscale(w, 2, L), L), gam, L)

    F2 = sub(add(sub(a2, smul(w, a1, L), L), sscale(r, 3, L), L), smul(w, w, L), L)

    F3 = add(add(a3, smul(r, a1, L), L), sscale(z, 2, L), L)

    t1 = sub(a4, smul(w, a3, L), L)
    t2 = add(t1, sscale(smul(r, a2, L), 2, L), L)
    zrw = add(z, smul(r, w, L), L)
    t3 = sub(t2, smul(zrw, a1, L), L)
    t4 = add(t3, sscale(smul(r, r, L), 3, L), L)
    t5 = sub(t4, sscale(smul(w, z, L), 2, L), L)
    g2 = smul(gam, gam, L)
    g4 = smul(g2, g2, L)
    F4 = sub(t5, smul(g4, A4t, L), L)

    u1 = add(a6, smul(r, a4, L), L)
    u2 = add(u1, smul(smul(r, r, L), a2, L), L)
    r3 = smul(smul(r, r, L), r, L)
    u3 = add(u2, r3, L)
    u4 = sub(u3, smul(z, a3, L), L)
    u5 = sub(u4, smul(smul(r, z, L), a1, L), L)
    u6 = sub(u5, smul(z, z, L), L)
    g6 = smul(g4, g2, L)
    F5 = sub(u6, smul(g6, A6t, L), L)

    return [F1, F2, F3, F4, F5]


def jacobian(X, a, A4t, A4tp, A6t, A6tp, L):
    """Jacobiano 5x5 (series) respecto de (gam, w, r, z, t)."""
    gam, w, r, z, t = X
    a1, a2, a3, a4, a6 = a
    Z = zero(L)
    ONE = const(1, L)

    J = [[Z] * 5 for _ in range(5)]
    J[0][0] = neg(ONE, L)
    J[0][1] = sscale(ONE, 2, L)

    J[1][1] = neg(add(a1, sscale(w, 2, L), L), L)
    J[1][2] = sscale(ONE, 3, L)

    J[2][2] = a1
    J[2][3] = sscale(ONE, 2, L)

    g2 = smul(gam, gam, L)
    g3 = smul(g2, gam, L)
    g4 = smul(g2, g2, L)
    J[3][0] = neg(sscale(smul(g3, A4t, L), 4, L), L)
    J[3][1] = neg(add(add(a3, smul(r, a1, L), L), sscale(z, 2, L), L), L)
    J[3][2] = sub(add(sscale(a2, 2, L), sscale(r, 6, L), L), smul(w, a1, L), L)
    J[3][3] = neg(add(a1, sscale(w, 2, L), L), L)
    J[3][4] = neg(smul(g4, A4tp, L), L)

    g5 = smul(g4, gam, L)
    g6 = smul(g4, g2, L)
    J[4][0] = neg(sscale(smul(g5, A6t, L), 6, L), L)
    J[4][2] = add(sub(add(a4, sscale(smul(r, a2, L), 2, L), L),
                      smul(z, a1, L), L), sscale(smul(r, r, L), 3, L), L)
    J[4][3] = neg(add(add(a3, smul(r, a1, L), L), sscale(z, 2, L), L), L)
    J[4][4] = neg(smul(g6, A6tp, L), L)
    return J


# ---------------------------------------------- resolucion 5x5 sobre series

def solve_series_matrix(M, b, L):
    """Resuelve M x = b (5x5, M constante invertible mod MOD) en (Z/MOD)[[S]]/(S^L)."""
    n = len(b)
    A = [row[:] for row in M]
    B = b[:]
    for col in range(n):
        piv = None
        for rr in range(col, n):
            if A[rr][col][0] % MOD[0] != 0:
                piv = rr
                break
        if piv is None:
            raise ZeroDivisionError("pivote no invertible en columna %d" % col)
        A[col], A[piv] = A[piv], A[col]
        B[col], B[piv] = B[piv], B[col]
        iv = sinv(A[col][col], L)
        A[col] = [smul(iv, A[col][j], L) for j in range(n)]
        B[col] = smul(iv, B[col], L)
        for rr in range(n):
            if rr != col and any(A[rr][col]):
                f = A[rr][col]
                A[rr] = [sub(A[rr][j], smul(f, A[col][j], L), L) for j in range(n)]
                B[rr] = sub(B[rr], smul(f, B[col], L), L)
    return B


def solve_linear_const(mat, rhs):
    """Sistema 5x5 constante sobre Z/MOD (pivotes invertibles)."""
    n = len(rhs)
    aug = [mat[r][:] + [rhs[r]] for r in range(n)]
    for col in range(n):
        piv = next(rr for rr in range(col, n) if aug[rr][col] % MOD[0] != 0)
        aug[col], aug[piv] = aug[piv], aug[col]
        iv = inv(aug[col][col])
        aug[col] = [(v * iv) % MOD[0] for v in aug[col]]
        for rr in range(n):
            if rr != col and aug[rr][col]:
                f = aug[rr][col]
                aug[rr] = [(u - f * w) % MOD[0] for u, w in zip(aug[rr], aug[col])]
    return [aug[r][n] for r in range(n)]


# ------------------------------------------------------------- solvers

def solve_naive(K, a_consts):
    """Metodo del paper: orden a orden, recomputando el residuo desde cero."""
    L = K + 1
    a = base_series(*a_consts, L)
    A4, A6 = A4_A6(L)
    X = [const(1, L), zero(L), zero(L), zero(L), zero(L)]
    X0 = [const(c, 1) for c in (1, 0, 0, 0, 0)]
    a0 = [[v[0]] for v in a]
    A4c, A6c = [0], [0]
    A4p, A6p = [A4[1] if L > 1 else 0], [A6[1] if L > 1 else 0]
    J0mat = jacobian(X0, a0, A4c, A4p, A6c, A6p, 1)
    J0 = [[J0mat[r][c][0] for c in range(5)] for r in range(5)]

    for j in range(1, L):
        Y = [v[:] for v in X]
        for v in Y:
            v[j] = 0
        Lj = j + 1
        Yj = [v[:Lj] for v in Y]
        aj = base_series(*a_consts, Lj)
        A4j, A6j = A4_A6(Lj)
        A4tj = compose(A4j, Yj[4], Lj)
        A6tj = compose(A6j, Yj[4], Lj)
        Fj = residual(Yj, aj, A4tj, A6tj, Lj)
        # F(X + delta S^j) = F(X) + J0 delta S^j (mod S^{j+1}) -> J0 delta = -[S^j]F
        rhs = [(-Fj[i][j]) % MOD[0] for i in range(5)]
        delta = solve_linear_const(J0, rhs)
        for i in range(5):
            X[i][j] = delta[i]
    return X, J0


def solve_newton(K, a_consts):
    """Iteracion de Newton con precision doblada (composicion de Horner)."""
    L = K + 1
    a = base_series(*a_consts, L)
    A4, A6 = A4_A6(L)
    A4p = deriv(A4, L)
    A6p = deriv(A6, L)
    X = [const(1, L), zero(L), zero(L), zero(L), zero(L)]
    m = 1
    while m < L:
        L2 = min(2 * m, L)
        Xt = [v[:L2] for v in X]
        aL = [v[:L2] for v in a]
        A4t = compose(A4[:L2], Xt[4], L2)
        A6t = compose(A6[:L2], Xt[4], L2)
        A4pt = compose(A4p[:L2], Xt[4], L2)
        A6pt = compose(A6p[:L2], Xt[4], L2)
        F = residual(Xt, aL, A4t, A6t, L2)
        J = jacobian(Xt, aL, A4t, A4pt, A6t, A6pt, L2)
        negF = [neg(v, L2) for v in F]
        delta = solve_series_matrix(J, negF, L2)
        Xn = [add(Xt[i], delta[i], L2) for i in range(5)]
        for i in range(5):
            X[i] = Xn[i] + [0] * (L - L2) if L2 < L else Xn[i]
        m = L2
    return X


def check_system(K=24, a_consts=None, mod=None, tag=""):
    if a_consts is None:
        a_consts = (5, 7, 11, 13, 17)
    MOD[0] = mod if mod is not None else 1000003
    out("== Sistema 5x5 de la seccion 5.2 sobre Z/%dZ, K=%d %s ==" % (MOD[0], K, tag))
    COUNT[0] = 0
    Xn, J0 = solve_naive(K, a_consts)
    c_naive = COUNT[0]
    COUNT[0] = 0
    Xw = solve_newton(K, a_consts)
    c_newton = COUNT[0]

    ok = all(Xn[i] == Xw[i] for i in range(5))
    out("   coeficientes (gamma, w, r, z, t) hasta grado %d:" % K)
    for nombre, i in [("gamma", 0), ("w", 1), ("r", 2), ("z", 3), ("t", 4)]:
        out("      %-5s: %s" % (nombre, Xn[i][:min(K + 1, 10)]))
    out("   naive == Newton (coeficiente a coeficiente): %s" % ("OK" if ok else "FALLA"))

    L = K + 1
    a = base_series(*a_consts, L)
    A4, A6 = A4_A6(L)
    A4t = compose(A4, Xw[4], L)
    A6t = compose(A6, Xw[4], L)
    F = residual(Xw, a, A4t, A6t, L)
    res0 = all(all(v == 0 for v in F[i]) for i in range(5))
    out("   residuo F(X_newton) = 0 mod S^%d: %s" % (K + 1, "OK" if res0 else "FALLA"))
    out("   J0 (Jacobiano constante) = %s" % (J0,))
    diag = [J0[i][i] % MOD[0] for i in range(5)]
    want = [(MOD[0] - 1) % MOD[0], (MOD[0] - 1) % MOD[0], 1,
            (MOD[0] - 1) % MOD[0], 1]
    good_diag = diag == want
    out("   diagonal de J0 = %s (esperada %s): %s"
        % (diag, want, "OK" if good_diag else "FALLA"))
    det = determinant(J0)
    good_det = (det % MOD[0]) == (MOD[0] - 1)
    out("   det J0 = %d mod %d (esperado -1): %s"
        % (det % MOD[0], MOD[0], "OK" if good_det else "FALLA"))
    ok = ok and res0 and good_diag and good_det
    out("   coste (multiplicaciones de coeficientes): naive=%d, Newton=%d, ratio=%.2f"
        % (c_naive, c_newton, c_naive / max(1, c_newton)))
    return ok, c_naive, c_newton


def determinant(M):
    n = len(M)
    A = [row[:] for row in M]
    det = 1
    for col in range(n):
        piv = next(rr for rr in range(col, n) if A[rr][col] % MOD[0] != 0)
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
            det = -det
        det = (det * A[col][col]) % MOD[0]
        iv = inv(A[col][col])
        for rr in range(col + 1, n):
            if A[rr][col]:
                f = (A[rr][col] * iv) % MOD[0]
                A[rr] = [(u - f * w) % MOD[0] for u, w in zip(A[rr], A[col])]
    return det % MOD[0]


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


def scaling():
    out("== Escalado de costes (multiplicaciones de coeficientes) sobre F_1000003 ==")
    MOD[0] = 1000003
    # K = potencias de 2: el doblado de Newton es exacto (sin pasos parciales)
    Ks = [8, 16, 32, 64, 128]
    cn, cw = [], []
    ok = True
    out("   %4s %14s %14s %10s" % ("K", "naive", "Newton", "ratio"))
    for K in Ks:
        COUNT[0] = 0
        solve_naive(K, (5, 7, 11, 13, 17))
        cn.append(COUNT[0])
        COUNT[0] = 0
        solve_newton(K, (5, 7, 11, 13, 17))
        cw.append(COUNT[0])
        out("   %4d %14d %14d %10.2f" % (K, cn[-1], cw[-1], cn[-1] / cw[-1]))
    sn = fit_slope(Ks[-3:], cn[-3:])
    sw = fit_slope(Ks[-3:], cw[-3:])
    out("   pendiente log-log (ultimos 3 K): naive = %.3f (esperado ~4), Newton = %.3f (esperado ~3)"
        % (sn, sw))
    good = (3.5 < sn < 4.6) and (2.5 < sw < 3.6)
    out("   ->", "OK" if good else "FALLA")
    return good


def main():
    p = 1000003
    ok1, _, _ = check_system(K=24, a_consts=(5, 7, 11, 13, 17), mod=p, tag="[cuerpo F_p]")
    ok2, _, _ = check_system(K=16, a_consts=(2, 3, 5, 7, 11), mod=p, tag="[cuerpo F_p]")
    # anillo local Z/p^2 Z (el de la seccion 7.1 de Zhang: unidades = residuo no nulo)
    ok3, _, _ = check_system(K=16, a_consts=(5, 7, 11, 13, 17), mod=p * p,
                             tag="[anillo local Z/p^2 Z]")
    ok4, _, _ = check_system(K=20, a_consts=(3, 11, 17, 23, 41), mod=p * p,
                             tag="[anillo local Z/p^2 Z]")
    ok5 = scaling()
    out("")
    out("===== RESUMEN ecdlp_series =====")
    out("  F_p   K=24      %s" % ("OK" if ok1 else "FALLA"))
    out("  F_p   K=16      %s" % ("OK" if ok2 else "FALLA"))
    out("  Z/p^2 K=16      %s" % ("OK" if ok3 else "FALLA"))
    out("  Z/p^2 K=20      %s" % ("OK" if ok4 else "FALLA"))
    out("  escalado        %s" % ("OK" if ok5 else "FALLA"))
    out("  veredicto global %s" % ("OK" if (ok1 and ok2 and ok3 and ok4 and ok5) else "FALLA"))
    flush()


if __name__ == "__main__":
    main()
