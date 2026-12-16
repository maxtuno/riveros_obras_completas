"""Redes elipticas (elliptic nets) exactas sobre F_p.

Implementa, tal como aparecen en Zhang (2026):

  * (3.2)  formula confluente del determinante para W_v             [net_value_det]
  * 3.2    polinomios de division P_j(x) con las recurrencias del paper
  * (3.5)  X_v = x_1 W_v^2 - W_{v+e} W_{v-e}
  * (3.6)  C_{b,v} = W_{bv}/W_v  (forma regular, sin dividir en ceros)
  * (3.9)  Omega(v), el peso soportado en las soluciones (Prop. 3.2)
  * 4.3    evaluacion de W_v por duplicacion memoizada (v grande)

Normalizacion (convencion [22] de Stange, ecuacion (3.1) del paper):
  W_{-v} = -W_v,  W_{e_i} = 1,  W_{e_i+e_j} = 1 (i != j),  W_{2 e_i} = Z_i.
En rango 1 esto es exactamente el polinomio de division: W_{(n)} = psi_n(P).
"""

from __future__ import annotations

# --------------------------------------------------------------------------
# polinomios en x sobre F_p (listas de coeficientes, grado creciente)
# --------------------------------------------------------------------------


def ptrim(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


def padd(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i, v in enumerate(a):
        out[i] = (out[i] + v) % p
    for i, v in enumerate(b):
        out[i] = (out[i] + v) % p
    return ptrim(out)


def psub(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i, v in enumerate(a):
        out[i] = (out[i] + v) % p
    for i, v in enumerate(b):
        out[i] = (out[i] - v) % p
    return ptrim(out)


def pmul(a, b, p):
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] = (out[i + j] + ai * bj) % p
    return ptrim(out)


def pscale(a, c, p):
    return ptrim([(ci * c) % p for ci in a])


def ppow(a, k, p):
    out = [1]
    base = ptrim(a)
    while k:
        if k & 1:
            out = pmul(out, base, p)
        base = pmul(base, base, p)
        k >>= 1
    return out


def peval(a, x, p):
    r = 0
    for c in reversed(a):
        r = (r * x + c) % p
    return r


def poly_F(curve):
    """F(x) = Z^2 = L(x)^2 + 4 N(x) como polinomio en x (paper: F = Z_1^2)."""
    p = curve.p
    L = [curve.a3 % p, curve.a1 % p]                      # a3 + a1 x
    Np = [curve.a6 % p, curve.a4 % p, curve.a2 % p, 1 % p]
    return padd(pmul(L, L, p), pscale(Np, 4, p), p)


# --------------------------------------------------------------------------
# polinomios de division P_j(x)  (paper 3.2)
#   psi_j = Z^{[2|j]} P_j(x) ,  [2|j] = 1 si j es par
#   F = Z^2 = L(x)^2 + 4 N(x) es un polinomio en x
# --------------------------------------------------------------------------


def division_polys(curve, nmax):
    """Lista P[0..nmax] de polinomios en x (mod p); P[0] es el polinomio nulo.

    Recurrencias del paper (con F = Z^2, eps = [2|k]):
        P_{2k+1} = F^{2 eps} P_{k+2} P_k^3 - F^{2(1-eps)} P_{k-1} P_{k+1}^3   (k >= 2)
        P_{2k}   = P_k ( P_{k+2} P_{k-1}^2 - P_{k-2} P_{k+1}^2 )               (k >= 3)
    """
    p = curve.p
    P = [None] * (nmax + 1)
    P[0] = []
    if nmax >= 1:
        P[1] = [1]
    if nmax >= 2:
        P[2] = [1]
    b2, b4, b6, b8 = curve.b2(), curve.b4(), curve.b6(), curve.b8()
    if nmax >= 3:
        P[3] = ptrim([b8 % p, (3 * b6) % p, (3 * b4) % p, b2 % p, 3 % p])
    if nmax >= 4:
        P[4] = ptrim([(b4 * b8 - b6 * b6) % p,
                      (b2 * b8 - b4 * b6) % p,
                      (10 * b8) % p,
                      (10 * b6) % p,
                      (5 * b4) % p,
                      b2 % p,
                      2 % p])
    F = poly_F(curve)
    F2 = pmul(F, F, p)
    for j in range(5, nmax + 1):
        if j % 2 == 1:
            k = (j - 1) // 2
            eps = 1 if (k % 2 == 0) else 0
            A = pmul(P[k + 2], ppow(P[k], 3, p), p)
            B = pmul(P[k - 1], ppow(P[k + 1], 3, p), p)
            # F^{2 eps} y F^{2(1-eps)} -> F^2 o 1
            # A y B pueden venir multiplicados por F2 segun paridad de k
            if eps:
                A = pmul(A, F2, p)
            else:
                B = pmul(B, F2, p)
            P[j] = psub(A, B, p)
        else:
            k = j // 2
            A = pmul(P[k + 2], ppow(P[k - 1], 2, p), p)
            B = pmul(P[k - 2], ppow(P[k + 1], 2, p), p)
            P[j] = pmul(P[k], psub(A, B, p), p)
    return P


def psi_value(P, n, x, y, curve):
    """psi_n(Q) evaluado en Q = (x,y) a partir de P[n] (solo x) y Z."""
    p = curve.p
    Z = (2 * y + curve.L(x)) % p
    val = peval(P[n], x, p)
    if n % 2 == 0:
        val = val * Z % p
    return val


# --------------------------------------------------------------------------
# (3.2)  formula confluente del determinante
# --------------------------------------------------------------------------

# base ordenada de L(u[O]) por orden de polo creciente:
#   polo 0: 1 ;  polo 2i (i>=1): x^i ;  polo 2i+3 (i>=0): x^i y


def ell_basis(u):
    """Lista de u pares (alpha, beta) que codifican f = x^alpha * y^beta."""
    out = [(0, 0)]
    o = 2
    while len(out) < u:
        if o % 2 == 0:
            out.append((o // 2, 0))
        else:
            out.append(((o - 3) // 2, 1))
        o += 1
    return out[:u]


def _n_coeffs(curve, x_i, order):
    """Coeficientes de N(x_i + w) en w, hasta w^{order-1}."""
    from math import comb
    p = curve.p
    a2, a4, a6 = curve.a2, curve.a4, curve.a6
    out = []
    for h in range(order):
        s = 0
        if 3 - h >= 0:
            s += comb(3, h) * pow(x_i, 3 - h, p)
        if 2 - h >= 0:
            s += a2 * comb(2, h) * pow(x_i, 2 - h, p)
        if 1 - h >= 0:
            s += a4 * comb(1, h) * pow(x_i, 1 - h, p)
        if h == 0:
            s += a6
        out.append(s % p)
    return out


def local_branch(curve, x_i, y_i, eps, order):
    """b_h = [w^h] y(x_i + w) en la rama eps*R_i  (eps = +1 o -1).

    Recursion del paper (prueba del Lema 3.1):
        b_0 = y_i  (eps=+1)  o  -L(x_i) - y_i  (eps=-1)
        b_h = (eps Z_i)^{-1} ( N_h - a_1 b_{h-1} - sum_{j=1}^{h-1} b_j b_{h-j} )
    """
    p = curve.p
    Z = curve.Z((x_i, y_i))
    assert Z != 0, "Z_i = 0 no admitido"
    b0 = y_i % p if eps == 1 else (-curve.L(x_i) - y_i) % p
    b = [b0]
    Nc = _n_coeffs(curve, x_i, order)
    inv = pow((eps * Z) % p, -1, p)
    for h in range(1, order):
        s = Nc[h]
        s = (s - curve.a1 * b[h - 1]) % p
        for j in range(1, h):
            s = (s - b[j] * b[h - j]) % p
        b.append(s * inv % p)
    return b


def det_mod(M, p):
    """Determinante de una matriz cuadrada mod p (eliminacion de Gauss)."""
    n = len(M)
    A = [row[:] for row in M]
    det = 1
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] % p:
                piv = r
                break
        if piv is None:
            return 0
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = (-det) % p
        det = det * A[c][c] % p
        inv = pow(A[c][c], -1, p)
        for r in range(c + 1, n):
            if A[r][c] % p:
                f = A[r][c] * inv % p
                rowc = A[c]
                rowr = A[r]
                for cc in range(c, n):
                    rowr[cc] = (rowr[cc] - f * rowc[cc]) % p
    return det


def net_value_det(curve, points, v):
    """W_v por la formula confluente (3.2).

    points: lista de puntos afines R_1..R_s (distintos x_i, Z_i != 0).
    v: vector entero de longitud s.  Devuelve W_v in F_p.
    """
    from math import comb
    p = curve.p
    steps = [(i, vi) for i, vi in enumerate(v) if vi != 0]
    if not steps:
        return 0                      # W_0 = 0
    ms = [abs(vi) for _, vi in steps]
    eps = [1 if vi > 0 else -1 for _, vi in steps]
    xs = [points[i][0] for i, _ in steps]
    ys = [points[i][1] for i, _ in steps]
    Zs = [curve.Z(points[i]) for i, _ in steps]
    u = sum(ms)
    if u == 0:
        return 0
    # si algun componente es +-1 (m=1, h=0) etc. la formula sigue valiendo;
    # u >= 1 siempre aqui.
    basis = ell_basis(u)
    # filas: (i,h) con 0 <= h < m_i, en orden i creciente y luego h
    rows = []
    for idx, m in enumerate(ms):
        b = local_branch(curve, xs[idx], ys[idx], eps[idx], m)
        for h in range(m):
            row = []
            for (alpha, beta) in basis:
                # coeficiente de w^h en x^alpha (x_i+w) * y^beta
                if beta == 0:
                    if h <= alpha:
                        row.append(comb(alpha, h) * pow(xs[idx], alpha - h, p) % p)
                    else:
                        row.append(0)
                else:
                    # convolucion de (x_i + w)^alpha con b
                    s = 0
                    for t in range(0, min(alpha, h) + 1):
                        s += comb(alpha, t) * pow(xs[idx], alpha - t, p) * b[h - t]
                    row.append(s % p)
            rows.append(row)
    if len(rows) != u:
        raise AssertionError("matriz no cuadrada: %d filas, %d columnas" % (len(rows), u))
    d = det_mod(rows, p)
    # prefactores
    val = d
    # (-1)^{sum h_i}
    sh = sum(m * (m - 1) // 2 for m in ms)
    if sh % 2:
        val = (-val) % p
    # prod eps_i^{m_i u + sum_{j>i} m_i m_j}
    for idx, m in enumerate(ms):
        e = m * u + sum(m * ms[j] for j in range(idx + 1, len(ms)))
        if e:
            val = val * pow(eps[idx] % p, e, p) % p
    # prod (-eps_i Z_i)^{h_i}
    for idx, m in enumerate(ms):
        h = m * (m - 1) // 2
        if h:
            val = val * pow((-eps[idx] * Zs[idx]) % p, h, p) % p
    # denominador prod_{i<j, eps_i = eps_j} (x_j - x_i)^{m_i m_j}
    for i in range(len(ms)):
        for j in range(i + 1, len(ms)):
            if eps[i] == eps[j]:
                e = ms[i] * ms[j]
                if e:
                    den = pow((xs[j] - xs[i]) % p, e, p)
                    if den == 0:
                        raise ZeroDivisionError("x_j = x_i")
                    val = val * pow(den, -1, p) % p
    return val % p


# --------------------------------------------------------------------------
# evaluacion por duplicacion memoizada (paper 4.3, final)
# --------------------------------------------------------------------------


class NetEvaluator:
    def __init__(self, curve, points, base_limit=6):
        """Red eliptica sobre los puntos dados (rango <= 2 en la practica)."""
        self.curve = curve
        self.points = list(points)
        self.base_limit = base_limit
        self.memo = {}
        s = len(points)
        for i in range(s):
            e = tuple(1 if j == i else 0 for j in range(s))
            self.memo[e] = 1
            self.memo[tuple(-c for c in e)] = curve.p - 1
        self.e1 = tuple(1 if j == 0 else 0 for j in range(s))

    def W(self, v):
        v = tuple(int(c) for c in v)
        key = v
        if key in self.memo:
            return self.memo[key]
        if all(c == 0 for c in v):
            self.memo[key] = 0
            return 0
        negv = tuple(-c for c in v)
        if negv in self.memo:
            val = (-self.memo[negv]) % self.curve.p
            self.memo[key] = val
            return val
        if max(abs(c) for c in v) <= self.base_limit:
            val = net_value_det(self.curve, self.points, v)
            self.memo[key] = val
            return val
        # paso de duplicacion (paper 4.3)
        if any(c % 2 for c in v):
            b = tuple(c % 2 for c in v)
        else:
            b = tuple(2 if j == 0 else 0 for j in range(len(v)))
        Wb = self.W(b)
        if Wb == 0:
            # ocurre si v es par y Z_1 = 0: no deberia pasar en el bloque impar
            raise ZeroDivisionError("W_b = 0 en duplicacion")
        # convencion del paper (4.3): u = (v+b)/2 , w = (v-b)/2
        u = tuple((c + d) // 2 for c, d in zip(v, b))
        w = tuple((c - d) // 2 for c, d in zip(v, b))
        e = self.e1
        up = tuple(c + d for c, d in zip(u, e))
        um = tuple(c - d for c, d in zip(u, e))
        wp = tuple(c + d for c, d in zip(w, e))
        wm = tuple(c - d for c, d in zip(w, e))
        num = (self.W(up) * self.W(um) % self.curve.p) * (self.W(w) ** 2) % self.curve.p
        num2 = (self.W(wp) * self.W(wm) % self.curve.p) * (self.W(u) ** 2) % self.curve.p
        val = (num - num2) % self.curve.p
        val = val * pow(Wb, -1, self.curve.p) % self.curve.p
        self.memo[key] = val
        return val


# --------------------------------------------------------------------------
# (3.5) X_v , (3.6) C_{b,v}
# --------------------------------------------------------------------------


def X_value(net, v):
    """X_v = x_1 W_v^2 - W_{v+e} W_{v-e}   (paper 3.5)."""
    p = net.curve.p
    v = tuple(v)
    e = net.e1
    Wv = net.W(v)
    ve = net.W(tuple(c + d for c, d in zip(v, e)))
    v_m = net.W(tuple(c - d for c, d in zip(v, e)))
    x1 = net.points[0][0]
    return (x1 * Wv * Wv - ve * v_m) % p


def C_value(net, v, b, Ppolys):
    """C_{b,v} = sum_j c_j X_v^j (W_v^2)^{l_b - j}  (paper 3.5/3.6), b impar > 0."""
    p = net.curve.p
    assert b % 2 == 1 and b > 0
    lb = (b * b - 1) // 2
    poly = Ppolys[b]
    assert len(poly) - 1 <= lb
    Wv = net.W(v)
    Wv2 = Wv * Wv % p
    Xv = X_value(net, v)
    # Horner en Xv con pesos (Wv2)^{lb-j}
    total = 0
    # sum_{j} c_j Xv^j Wv2^{lb-j}
    pwW = [1] * (lb + 1)
    for i in range(1, lb + 1):
        pwW[i] = pwW[i - 1] * Wv2 % p
    for j, cj in enumerate(poly):
        if cj:
            total = (total + cj * pow(Xv, j, p) % p * pwW[lb - j]) % p
    return total % p


def chain_from_M(M, Y):
    """Cadena 0 = A_0 < A_1 < ... < A_t = M con diferencias impares (paper 4.3).

    Expansion base-Y de M; cada digito par no nulo c se parte en (c-1)+1;
    los sumandos positivos impares resultantes se suman en orden creciente
    de peso (de menor a mayor), y los puntos A_j son las sumas acumuladas.
    """
    digits = []
    m = M
    place = 1
    while m:
        c = m % Y
        m //= Y
        if c == 0:
            pass
        elif c % 2 == 1:
            digits.append((place, c))
        else:
            digits.append((place, c - 1))
            digits.append((place, 1))
        place *= Y
    # ordenar por valor del sumando
    terms = []
    for place, c in digits:
        terms.append(c * place)
    terms.sort(reverse=True)
    A = [0]
    acc = 0
    for t in terms:
        acc += t
        A.append(acc)
    assert A[-1] == M
    for j in range(len(A) - 1):
        assert (A[j + 1] - A[j]) % 2 == 1, "diferencia no impar"
    return A


def Omega_summands(net, v, A, Ppolys_cache):
    """Los t sumandos de (3.9) para la cadena A = [A_0=0,...,A_t=M]."""
    p = net.curve.p
    e = net.e1
    t = len(A) - 1

    def scale(k, vec):
        return tuple(k * c for c in vec)

    pv = {}
    for h in range(t + 1):
        Ahv = scale(A[h], v)
        pv[h] = net.W(tuple(c + d for c, d in zip(Ahv, e)))
    terms = []
    for j in range(t):
        b = A[j + 1] - A[j]
        C = C_value(net, v, b, Ppolys_cache)
        if C == 0:
            terms.append(0)
            continue
        idx = scale(A[j + 1] + A[j], v)
        idx = tuple(c + 2 * d for c, d in zip(idx, e))
        term = C * net.W(idx) % p
        for h in range(t + 1):
            if h == j or h == j + 1:
                continue
            ph = pv[h]
            term = term * ph % p * ph % p
        terms.append(term % p)
    return terms


def Omega(net, v, A, Ppolys_cache):
    """Omega(v) de (3.9) para la cadena A = [A_0=0,...,A_t=M]."""
    terms = Omega_summands(net, v, A, Ppolys_cache)
    return sum(terms) % net.curve.p
