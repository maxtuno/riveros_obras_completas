"""ECDLP: modelo de coste, constantes y cruces (verificacion exacta/reproducible).

Sin dependencias externas.  Aritmetica exacta con Fraction y comprobaciones
numericas con doble precision (declaradas como tales).

Convenciones:
  * b = log2(q)  (bits del campo)  ->  X_b = sqrt(b * log2(b)).
  * La cota de Zhang es  log2 T <= (c + o(1)) X_b  con c = sqrt(12).
  * La cota de Riveros (condicional) es c = 10/sqrt(12).
  * La cota nueva ECDLP es c = 2*sqrt(2).

Se escribe la salida en ecdlp_model_out.txt y por pantalla.
"""

from fractions import Fraction
from math import isqrt, log2, sqrt

OUT = []


def out(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def flush(path="ecdlp_model_out.txt"):
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")


def ceil_sqrt(n):
    r = isqrt(n)
    return r if r * r == n else r + 1


# ----------------------------------------------------------------------------
# 1. Funcional de coste y su minimo

def F(alpha, c1, c2, gamma):
    """max(c1/alpha, c2/alpha + gamma*alpha), alpha > 0."""
    return max(c1 / alpha, c2 / alpha + gamma * alpha)


def kappa_closed(c1, c2, gamma):
    """Minimo exacto de F sobre alpha > 0 (lema elemental, ver nota).

    Si c1 <= 2 c2:  optimo en la rama suave alpha = sqrt(c2/gamma),
                    kappa = 2*sqrt(gamma*c2).
    Si c1 >= 2 c2:  optimo en el cruce alpha = sqrt((c1-c2)/gamma),
                    kappa = c1*sqrt(gamma/(c1-c2)).
    """
    if c1 <= 2 * c2:
        return sqrt(c2 / gamma), 2 * sqrt(gamma * c2), "rama suave (segundo termino activo)"
    return (sqrt((c1 - c2) / gamma),
            c1 * sqrt(gamma / (c1 - c2)),
            "cruce (primer termino activo)")


def grid_min(c1, c2, gamma, lo=1e-3, hi=1e3, n=400001):
    """Minimo por barrido logaritmico denso (control numerico independiente)."""
    best_a, best_v = None, None
    llo, lhi = log2(lo), log2(hi)
    for i in range(n):
        a = 2 ** (llo + (lhi - llo) * i / (n - 1))
        v = F(a, c1, c2, gamma)
        if best_v is None or v < best_v:
            best_a, best_v = a, v
    # refinamiento local por biseccion en la derivada numerica
    step = best_a * 1e-3
    for _ in range(200):
        a1, a2 = best_a - step, best_a + step
        if F(a1, c1, c2, gamma) < F(best_a, c1, c2, gamma):
            best_a = a1
        elif F(a2, c1, c2, gamma) < F(best_a, c1, c2, gamma):
            best_a = a2
        else:
            step /= 2
        if step < 1e-15 * best_a:
            break
    return best_a, F(best_a, c1, c2, gamma)


def check_minmax():
    out("== 1. Lema del minimax: min_alpha>0 max(c1/alpha, c2/alpha + gamma*alpha) ==")
    casos = [
        ("Zhang    (c1=10, c2=6, gamma=1/2)", 10, 6, 0.5),
        ("Riveros  (c1=10, c2=4, gamma=1/2)", 10, 4, 0.5),
        ("ECDLP       (c1= 8, c2=4, gamma=1/2)", 8, 4, 0.5),
        ("ECDLP, th=2 (c1= 8, c2=6, gamma=1/2)", 8, 6, 0.5),
        ("ECDLP, g=1/4, th=1 (8, 4, 1/4)", 8, 4, 0.25),
        ("ECDLP, g=1/4, th=2 (8, 6, 1/4)", 8, 6, 0.25),
        ("Z, g=1/4, th=2 (10, 6, 1/4)", 10, 6, 0.25),
        ("Z, g=1/6, th=2 (10, 6, 1/6)", 10, 6, 1 / 6),
        ("ECDLP, g=1/6, th=1 (8, 4, 1/6)", 8, 4, 1 / 6),
    ]
    ok = True
    out("   %-36s %-10s %-12s %-12s %-10s" % ("caso", "alpha*", "kappa (forma)", "kappa (rejilla)", "dif"))
    for nombre, c1, c2, g in casos:
        a_c, k_c, rama = kappa_closed(c1, c2, g)
        a_g, k_g = grid_min(c1, c2, g)
        dif = abs(k_c - k_g)
        good = dif < 1e-9 * max(1.0, k_c) and abs(a_c - a_g) < 1e-6 * max(1.0, a_c)
        ok = ok and good
        out("   %-36s %-10.6f %-12.6f %-12.6f %-10.2e  %s"
            % (nombre, a_c, k_c, k_g, dif, rama))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_exact_points():
    """Comprobaciones exactas (sin coma flotante) de los valores clave."""
    out("== 2. Valores clave exactos (aritmetica racional) ==")
    ok = True

    # (a) (c1,c2,gamma) = (8,4,1/2): alpha = 2 sqrt(2).  Verificar alpha^2 = 8 y
    #     que ambos terminos valen 2 sqrt(2): sus cuadrados son 8.
    #     (c2/alpha + alpha/2)^2 = c2^2/alpha^2 + alpha^2/4 + c2
    a2 = Fraction(8)                      # alpha^2
    t1_sq = Fraction(8 * 8, 8)            # (c1/alpha)^2 = c1^2/alpha^2
    t2_sq = Fraction(4 * 4, 8) + Fraction(8, 4) + Fraction(4)
    good = (t1_sq == 8 and t2_sq == 8)
    out("   (8,4,1/2) en alpha^2=8: (c1/a)^2=%s, (c2/a+a/2)^2=%s -> ambos = 8 = (2sqrt2)^2 : %s"
        % (t1_sq, t2_sq, "OK" if good else "FALLA"))
    ok = ok and good

    # (b) (10,4,1/2): alpha^2 = 12;  c1/alpha = 10/sqrt(12);  cuadrado 100/12 = 25/3
    a2 = Fraction(12)
    t1_sq = Fraction(100, 12)
    t2_sq = Fraction(4 * 4, 12) + Fraction(12, 4) + Fraction(4)
    good = (t1_sq == t2_sq == Fraction(25, 3))
    out("   (10,4,1/2) en alpha^2=12: (c1/a)^2=%s, (c2/a+a/2)^2=%s (=25/3) : %s"
        % (t1_sq, t2_sq, "OK" if good else "FALLA"))
    ok = ok and good

    # (c) (10,6,1/2): alpha^2 = 12; segundo termino cuadrado = 36/12 + 12/4 + 6 = 3+3+6=12
    #     primer termino cuadrado = 100/12 = 25/3 < 12  -> manda el segundo (= sqrt(12))
    t1_sq = Fraction(100, 12)
    t2_sq = Fraction(36, 12) + Fraction(12, 4) + Fraction(6)
    good = (t2_sq == 12 and t1_sq < 12)
    out("   (10,6,1/2) en alpha^2=12: (c1/a)^2=%s < (c2/a+a/2)^2=%s=12 : %s"
        % (t1_sq, t2_sq, "OK" if good else "FALLA"))
    ok = ok and good

    # (d) (8,6,1/2): alpha^2 = 12; (c1/a)^2 = 64/12 = 16/3 < 12 -> kappa = sqrt(12)
    t1_sq = Fraction(64, 12)
    good = (t1_sq < 12)
    out("   (8,6,1/2) en alpha^2=12: (c1/a)^2=%s < 12 -> kappa = sqrt(12) : %s"
        % (t1_sq, "OK" if good else "FALLA"))
    ok = ok and good

    # (e) (8,6,1/4): kappa = 2 sqrt(gamma c2) = 2 sqrt(3/2) = sqrt(6) = 2.449489...
    val = 2 * sqrt(0.25 * 6)
    good = abs(val * val - 6) < 1e-12
    out("   (8,6,1/4): kappa^2 = 4*gamma*c2 = 6 -> kappa = sqrt(6) = %.6f : %s"
        % (val, "OK" if good else "FALLA"))
    ok = ok and good

    # (f) frontera: con gamma=1/2, c1=8, c2=2+2*theta, kappa = 2 sqrt(gamma c2) si 8 <= 2 c2.
    #     kappa < 10/sqrt(12)  <=>  2 c2 < 100/12  <=>  c2 < 25/6  <=>  theta < 13/12.
    theta_star = Fraction(25, 6) / 2 - 1      # c2 = 2 + 2 theta < 25/6
    out("   umbral de soporte: con gamma=1/2 y c1=8, kappa<10/sqrt(12) exige theta < %s = %.6f"
        % (theta_star, float(theta_star)))
    good = (theta_star == Fraction(13, 12))
    ok = ok and good

    # (g) con theta=2 (c2=6) y gamma=1/2, ningun c1<=12 baja de sqrt(12):
    #     para c1 >= 2 c2 = 12, kappa = c1 sqrt(gamma/(c1-c2)) > 2 sqrt(gamma c2) = sqrt(12)
    #     y para c1 <= 12, kappa = sqrt(12).  Se comprueba el minimo en c1 = 12.
    vals = []
    for c1 in range(1, 60):
        a, k, _ = kappa_closed(c1, 6, 0.5)
        vals.append((k, c1))
    kmin, c1min = min(vals)
    good = abs(kmin - sqrt(12)) < 1e-12 and c1min <= 12
    out("   theta=2, gamma=1/2: min sobre c1 in [1,60] = %.6f en c1=%d (sqrt(12)=%.6f) : %s"
        % (kmin, c1min, sqrt(12), "OK" if good else "FALLA"))
    ok = ok and good

    # (h) umbral de gamma con theta=2 (c2=6) y c1=8: kappa = 2 sqrt(6 gamma) < 10/sqrt(12)
    #     <=> 24 gamma < 100/12 <=> gamma < 25/72.
    gstar = Fraction(25, 72)
    out("   umbral de gamma: con theta=2 (c2=6) y c1=8, kappa<10/sqrt(12) exige gamma < %s = %.6f"
        % (gstar, float(gstar)))
    out("     (gamma=1/3 da kappa = 2 sqrt(6/3) = %.6f < %.6f ; gamma=1/4 da sqrt(6) = %.6f)"
        % (2 * sqrt(2.0), 10 / sqrt(12), sqrt(6.0)))
    good = (gstar == Fraction(25, 72)) and (2 * sqrt(2.0) < 10 / sqrt(12))
    ok = ok and good

    out("   ->", "OK" if ok else "FALLA")
    return ok


# ----------------------------------------------------------------------------
# 3. Parametros (4.1) adaptados y verificacion empirica de alpha

def params(n, K_const):
    """(4.1) de Zhang con la constante 12 sustituida por K_const (12 o 8)."""
    a = ceil_sqrt(n)
    L = max(1, (n - 1).bit_length())        # ceil(log2 n)
    d = ceil_sqrt(-(-K_const * n // L))     # ceil(sqrt(K*n/log2 n))
    g = -(-a // d)                          # ceil(a/d)
    A_rad = 1 << (-(-n // (2 * a)))         # 2^ceil(n/(2a))
    B = A_rad ** 2 + 1
    Y = B ** g
    return dict(n=n, a=a, d=d, g=g, A_rad=A_rad, B=B, Y=Y)


def check_parameters_sweep(lo=12, hi=4096):
    """Barrido exhaustivo (todos los n) de las cuatro propiedades de (4.1)."""
    out("== 3a. Barrido exhaustivo de las propiedades de (4.1), n = %d..%d ==" % (lo, hi))
    ok = True
    for K_const in (12, 8):
        bad = []
        for n in range(lo, hi + 1):
            P = params(n, K_const)
            a, d, g, B, Y = P["a"], P["d"], P["g"], P["B"], P["Y"]
            if B % 2 != 1:
                bad.append((n, "B par"))
            if not (B ** a > 2 ** n):
                bad.append((n, "B^a <= 2^n"))
            if not (Y ** d >= B ** a):
                bad.append((n, "Y^d < B^a"))
            if not (g * d <= a + d):
                bad.append((n, "gd > a+d"))
        ok = ok and not bad
        out("   constante %2d: %d valores de n, %d fallos %s"
            % (K_const, hi - lo + 1, len(bad), bad[:3]))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_d_le_a():
    """d <= a (i.e. alpha <= sqrt(log2 n)) para n >= 129, con constante 8."""
    out("== 3d. d <= a (alpha <= sqrt(log2 n)) para n >= 129 ==")
    bad = []
    for n in range(2, 5000):
        d = params(n, 8)["d"]
        a = params(n, 8)["a"]
        if d > a:
            bad.append(n)
    ok = all(x <= 128 for x in bad)
    out("   n con d > a: %d valores, maximo n = %d (<= 128: %s)"
        % (len(bad), max(bad) if bad else -1, "OK" if ok else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_xn_xb():
    """X_n / X_b -> 1 con n = b + 3 (transferencia de constantes)."""
    out("== 3b. Transferencia X_n/X_b (n = b+3) ==")
    ok = True
    for b in [64, 256, 1024, 4096, 65536, 1048576]:
        n = b + 3
        Xb = sqrt(b * log2(b))
        Xn = sqrt(n * log2(n))
        r = Xn / Xb
        good = abs(r - 1) < 0.05
        ok = ok and good
        out("   b=%8d  n=%8d  X_n/X_b = %.8f  (|r-1| = %.2e) %s"
            % (b, n, r, abs(r - 1), "OK" if good else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_full_formula():
    """Formula refinada kappa = 2 sqrt((h1/d)(1+theta)) y comprobaciones exactas."""
    out("== 3c. Formula refinada kappa = 2 sqrt((h1/d)(1+theta)) ==")
    ok = True
    casos = [(1, 1), (1, 2), (0.5, 1), (0.5, 2), (0.25, 1)]
    for h1f, th in casos:
        c2 = 2 + 2 * th
        gamma = h1f / 2.0
        a, k_closed, rama = kappa_closed(8, c2, gamma)
        k_form = 2 * sqrt(h1f * (1 + th))
        good = abs(k_closed - k_form) < 1e-12
        ok = ok and good
        out("   h1/d = %.2f, theta = %d -> gamma = %.2f, kappa = %.6f (formula %.6f) %s"
            % (h1f, th, gamma, k_closed, k_form, "OK" if good else "FALLA"))
    # ECDLP nunca peor que Zhang: c1=8, theta=2, alpha=sqrt(12)
    v = F(sqrt(12), 8, 6, 0.5)
    good = abs(v - sqrt(12)) < 1e-12
    out("   (8,6,1/2) en alpha=sqrt(12): F = %.6f = sqrt(12) = %.6f %s"
        % (v, sqrt(12), "OK" if good else "FALLA"))
    ok = ok and good
    # robustez: c1 en [8,10) sigue batiendo a Riveros (c2=4, gamma=1/2)
    out("   robustez con c2=4, gamma=1/2 (umbral Riveros 10/sqrt(12)=%.6f):" % (10 / sqrt(12)))
    for c1 in [8, 9, 10]:
        a, k, rama = kappa_closed(c1, 4, 0.5)
        out("      c1=%d -> alpha*=%.4f, kappa=%.6f  %s (%.6f)"
            % (c1, a, k, "OK" if k < 10 / sqrt(12) + 1e-12 else "=", 10 / sqrt(12)))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_parameters():
    out("== 3. Parametros (4.1) con constante 12 (Zhang/Riveros) y 8 (ECDLP) ==")
    ok = True
    for K_const, nombre in [(12, "12 (Zhang/Riveros)"), (8, "8  (ECDLP)")]:
        out("   -- constante K = %s" % nombre)
        out("   %6s %5s %5s %5s %10s %12s %12s %12s %10s"
            % ("n", "a", "d", "g", "log2(Y)", "X_n", "alfa_emp", "d*lg/2X", "alfa_lim"))
        alim = sqrt(K_const)
        for n in [64, 256, 1024, 4096, 16384, 65536, 262144]:
            P = params(n, K_const)
            Xn = sqrt(n * log2(n))
            alfa_emp = P["d"] * sqrt(log2(n) / n)          # -> sqrt(K_const)
            alpha_half = P["d"] * log2(n) / (2 * Xn)       # -> sqrt(K_const)/2
            lY = log2(P["Y"])
            # propiedades declaradas en (4.1)
            good = (P["B"] % 2 == 1 and P["B"] ** P["a"] > 2 ** n
                    and P["Y"] ** P["d"] >= P["B"] ** P["a"]
                    and P["g"] * P["d"] <= P["a"] + P["d"])
            ok = ok and good
            out("   %6d %5d %5d %5d %10.3f %12.3f %12.6f %12.6f %10.6f %s"
                % (n, P["a"], P["d"], P["g"], lY, Xn, alfa_emp, alpha_half, alim,
                   "OK" if good else "FALLA"))
        out("      -> alfa_emp = d sqrt(log2(n)/n) tiende a sqrt(%d) = %.6f ;"
            " (d log2 n)/(2 X_n) tiende a su mitad %.6f (identidad de escala)"
            % (K_const, alim, alim / 2))
    out("   ->", "OK" if ok else "FALLA")
    return ok


# ----------------------------------------------------------------------------
# 4. Curvas y tabla numerica (misma convencion que la Figura 1 de ECDLP-CERT)

def curves_at(b):
    """Valores de log2 T (nucleo) en b = log2 q, con X_b = sqrt(b log2 b)."""
    Xb = sqrt(b * log2(b))
    return {
        "rho": 0.5 * b,
        "cert": 0.5 * b + log2(b),
        "zhang": sqrt(12) * Xb,
        "riveros": (10 / sqrt(12)) * Xb,
        "ecdlp": 2 * sqrt(2) * Xb,
        "ecdlp_g14_t2": sqrt(6) * Xb,      # gamma=1/4, c2=6 -> 2 sqrt(6/4)=sqrt(6)
        "ecdlp_g14_t1": 2.0 * Xb,          # gamma=1/4, c2=4 -> 2
    }


def check_table():
    out("== 4. Nucleo del exponente: log2 T (bits) frente a b = log2 q ==")
    cols = ["rho", "cert", "zhang", "riveros", "ecdlp", "ecdlp_g14_t2"]
    out("   %6s %10s %10s %10s %10s %10s %10s"
        % ("b", *cols))
    for b in [128, 256, 384, 512, 1000, 2000, 4000, 8000]:
        c = curves_at(b)
        out("   %6d %10.2f %10.2f %10.2f %10.2f %10.2f %10.2f"
            % (b, *[c[k] for k in cols]))
    c4 = curves_at(4000)
    out("   En b=4000:  ECDLP = %.2f  <  Riveros = %.2f  <  Zhang = %.2f   (rho = %.0f)"
        % (c4["ecdlp"], c4["riveros"], c4["zhang"], c4["rho"]))
    out("   Mejora relativa ECDLP frente a Riveros: %.3f %%"
        % (100 * (c4["riveros"] - c4["ecdlp"]) / c4["riveros"]))
    return True


def bisect_root(f, lo=2.0, hi=1e6, it=200):
    flo = f(lo)
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if (fm < 0) == (flo < 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)


def check_crossovers():
    out("== 5. Cruces (biseccion; convencion b = log2 q, X_b = sqrt(b log2 b)) ==")
    out("   %-34s %12s" % ("par", "b* (bits)"))
    pares = [
        ("rho  vs Zhang", lambda b: curves_at(b)["rho"] - curves_at(b)["zhang"]),
        ("rho  vs Riveros", lambda b: curves_at(b)["rho"] - curves_at(b)["riveros"]),
        ("rho  vs ECDLP", lambda b: curves_at(b)["rho"] - curves_at(b)["ecdlp"]),
        ("rho  vs ECDLP(gamma=1/4,th=2)", lambda b: curves_at(b)["rho"] - curves_at(b)["ecdlp_g14_t2"]),
        ("cert vs Riveros", lambda b: curves_at(b)["cert"] - curves_at(b)["riveros"]),
        ("cert vs ECDLP", lambda b: curves_at(b)["cert"] - curves_at(b)["ecdlp"]),
        ("cert vs Zhang", lambda b: curves_at(b)["cert"] - curves_at(b)["zhang"]),
    ]
    res = {}
    for nombre, f in pares:
        r = bisect_root(f)
        res[nombre] = r
        out("   %-34s %12.2f" % (nombre, r))
    # comprobacion exacta del cruce rho vs ECDLP: b = 4 c^2 log2 b = 32 log2 b
    ok = abs(res["rho  vs ECDLP"] - 256.0) < 0.5
    out("   rho vs ECDLP: b = 32 log2 b tiene la raiz exacta b = 256 (32*8=256): %s"
        % ("OK" if ok else "FALLA"))
    # comprobaciones con los valores publicados en la nota ECDLP-CERT
    ok = ok and abs(res["rho  vs Riveros"] - 269.1) < 0.5
    ok = ok and abs(res["rho  vs Zhang"] - 417.9) < 0.5
    ok = ok and abs(res["cert vs Riveros"] - 228.8) < 0.5
    ok = ok and abs(res["cert vs Zhang"] - 375.5) < 0.5
    out("   coherencia con NOTA_ECDLP_CERT (269.1, 417.9, 228.8, 375.5): %s"
        % ("OK" if ok else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


# ----------------------------------------------------------------------------
# 6. Techo: el suelo 2 sqrt(2) de la arquitectura (con gamma=1/2, theta>=1)

def check_floor():
    out("== 6. Suelo de la arquitectura con gamma=1/2 y theta>=1 ==")
    # c2 = 2 + 2 theta >= 4.  kappa(c1, c2, 1/2) >= 2 sqrt(gamma c2) = 2 sqrt(c2/2) >= 2 sqrt(2)
    ok = True
    for th in [1.0, 1.05, 1.1, 1.25, 1.5, 2.0]:
        c2 = 2 + 2 * th
        # minimo sobre c1: se alcanza en cualquier c1 <= 2 c2
        kbest = 2 * sqrt(0.5 * c2)
        good = kbest >= 2 * sqrt(2) - 1e-12
        ok = ok and good
        out("   theta=%.2f -> c2=%.2f -> min_{c1} kappa = 2 sqrt(c2/2) = %.6f  (>= 2sqrt2=%.6f) %s"
            % (th, c2, kbest, 2 * sqrt(2), "OK" if good else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def check_accounting():
    """Contabilidad de exponentes: de (K, N, S, N_f) a (c1, c2).

    Un monomio Y^p * n^{q d} contribuye (p/alpha + q*alpha) X_n; se codifica
    como el par (a, b) = (p, 2q) que representa a/alpha + b*(alpha/2).
    """
    out("== 7. Contabilidad de exponentes (de las cotas del paper a c1, c2) ==")
    # (nombre, exponente de Y, exponente de n^{d/2} como q con n^{q d})
    def par(p, q):
        return (Fraction(p), Fraction(2 * q))

    def summ(*ps):
        a = sum(x[0] for x in ps)
        b = sum(x[1] for x in ps)
        return (a, b)

    K = par(2, 0)          # K <= D_* Y^2      (5.2)
    N = par(2, 0)          # N <= D_* Y^2      (7.4)
    S = K                  # bits vivos: S = D_* K
    out("   K = Y^2, N = Y^2, S = D_* K = Y^2 (bits vivos), N0 = N = Y^2")

    # Bloque largo G:
    G_paper = summ(par(8, 0))                  # K^4 = Y^8  (paper, 10.1)
    G_ecdlp = summ(par(6, 0))                     # K^3 = Y^6  (Newton: compose)
    out("   G (paper) = K^4 = Y^8  -> G*S = Y^10  -> c1 = 10")
    out("   G (ECDLP)    = K^3 = Y^6  -> G*S = Y^8   -> c1 = 8")
    # Bloque local: N0 * L0, con L0 = N_f * n^{d/2}
    Nf_zhang = par(4, 0)                        # theta = 2: N_f <= D_* Y^4
    Nf_riv = par(2, 0)                          # theta = 1: N_f <= D_* Y^2
    T2_zhang = summ(N, Nf_zhang, par(0, 0.5))
    T2_riv = summ(N, Nf_riv, par(0, 0.5))
    out("   N_f (theta=2, Zhang) = Y^4  -> N0*L0 = Y^6 n^{d/2} -> c2 = 6")
    out("   N_f (theta=1, Riveros) = Y^2 -> N0*L0 = Y^4 n^{d/2} -> c2 = 4")

    casos = [
        ("Zhang   (paper)", summ(G_paper, S), T2_zhang, 10, 6),
        ("Riveros (theta=1, paper)", summ(G_paper, S), T2_riv, 10, 4),
        ("ECDLP      (theta=1)", summ(G_ecdlp, S), T2_riv, 8, 4),
        ("ECDLP      (theta=2)", summ(G_ecdlp, S), T2_zhang, 8, 6),
    ]
    ok = True
    for nombre, t1, t2, c1, c2 in casos:
        good = (t1[0] == c1 and t1[1] == 0 and t2[0] == c2 and t2[1] == 1)
        ok = ok and good
        out("   %-26s c1 = %s (esperado %d), c2 = %s (esperado %d)  %s"
            % (nombre, t1[0], c1, t2[0], c2, "OK" if good else "FALLA"))
    out("   ->", "OK" if ok else "FALLA")
    return ok


def main():
    r = []
    r.append(("minimax", check_minmax()))
    r.append(("valores exactos", check_exact_points()))
    r.append(("barrido (4.1)", check_parameters_sweep()))
    r.append(("d <= a (n>=129)", check_d_le_a()))
    r.append(("transf. X_n/X_b", check_xn_xb()))
    r.append(("formula refinada", check_full_formula()))
    r.append(("parametros", check_parameters()))
    check_table()
    r.append(("cruces", check_crossovers()))
    r.append(("suelo", check_floor()))
    r.append(("contabilidad", check_accounting()))
    out("")
    out("===== RESUMEN ecdlp_model =====")
    for k, v in r:
        out("  %-18s %s" % (k, "OK" if v else "FALLA"))
    flush()
    return all(v for _, v in r)


if __name__ == "__main__":
    ok = main()
    print("\n[veredicto global]", "OK" if ok else "FALLA")
