"""Implementacion de las secciones 3 y 4 del paper de Zhang (2026).

  * (4.1)  eleccion de parametros a, d, g, A_rad, B, Y
  * (4.2)  consultas sobre esferas  {x in Z^{k0} : ||x||^2 = J}  ->  sum_x Omega(v(x))
  * 4.2    recuperacion del orden  y  del logaritmo discreto por esferas
  * Lema 4.1  extraccion de digitos por subsumas no nulas
  * 4.3    cadena 0 = A_0 < ... < A_t = M con diferencias impares y factorizacion (4.3)
  * 4.1    digitos de Pohlig-Hellman para el bloque 2-primario (implementado aqui)

La maquinaria theta/Gaussiana de las secciones 5-9 NO se implementa: las sumas
sobre esferas se evaluan por enumeracion directa exacta.  Eso reproduce la
algoritmo tal como esta enunciado (mismos pesos, mismas consultas) pero con
coste exponencial en n; ver README.md para las mediciones.

Sustituciones declaradas respecto del paper:
  * #E(k) y ord(P) exactos se obtienen por enumeracion en vez de Schoof
    (solo factible para p pequeno; es el unico papel de Schoof aqui).
  * El bloque p-primario no aparece porque trabajamos con p > 3 (Semaev/Kedlaya
    solo se usaria en caracteristica p).
"""

from __future__ import annotations
from math import isqrt, ceil, log2

from ecfp import Curve
from nets import (division_polys, NetEvaluator, C_value, Omega, chain_from_M)


# ---------------------------------------------------------------------- (4.1)
def params(n):
    a = isqrt(n)
    if a * a < n:
        a += 1
    L = max(1, ceil(log2(n)))
    d = isqrt(-(-12 * n // L))
    if d * d < -(-12 * n // L):
        d += 1
    g = -(-a // d)
    A_rad = 1 << (-(-n // (2 * a)))
    B = A_rad * A_rad + 1
    Y = B ** g
    return dict(n=n, a=a, d=d, g=g, A_rad=A_rad, B=B, Y=Y,
                Jstar=a * (B - 1) ** 2 // 4)


def balanced_expansion(i, B, k0):
    """Digitos balanceados de i en base B (Lema 4.1).  Devuelve x con ||x||^2."""
    h = (B - 1) // 2
    x = []
    t = i
    for _ in range(k0):
        r = t % B
        if r > h:
            r -= B
        x.append(r)
        t = (t - r) // B
    return x, t


def sphere_points(k0, J):
    """Todos los x in Z^{k0} con sum x_j^2 = J (generador, orden lexicografico)."""
    if k0 == 0:
        if J == 0:
            yield ()
        return
    r = isqrt(J)
    for c in range(-r, r + 1):
        rest = J - c * c
        for tail in sphere_points(k0 - 1, rest):
            yield (c,) + tail


# ------------------------------------------------------------ utilidades varias
def v2(m):
    e = 0
    while m % 2 == 0:
        m //= 2
        e += 1
    return e, m


# --------------------------------------------------------------------- solver
class SphereSolver:
    """Orden y logaritmo discreto por esferas (secciones 3-4 del paper)."""

    def __init__(self, curve, P, Q=None, n_override=None, verbose=False,
                 restrict_centers=True, full_J_range=False):
        self.E = curve
        self.P = P
        self.Q = Q
        self.verbose = verbose
        self.q = curve.p                       # campo primo: q = p
        self.n = 3 + ceil(log2(self.q)) if n_override is None else n_override
        self.prm = params(self.n)
        self.a, self.d, self.g = self.prm["a"], self.prm["d"], self.prm["g"]
        self.B, self.Y, self.A_rad = self.prm["B"], self.prm["Y"], self.prm["A_rad"]
        self.Jstar = self.prm["Jstar"]
        self.restrict_centers = restrict_centers
        self.full_J_range = full_J_range
        self.nq = 0            # numero de sumas sobre esferas evaluadas
        self.nw = 0            # numero de evaluaciones de peso Omega
        self._wcache = {}
        self.net = None
        self.Pp = None
        self.A = None
        self.M = None

    # ---- preparacion de la red, la cadena y los polinomios de division
    def prepare(self, M, rank2=False):
        self.M = M
        E = self.E
        pts = [self.P] if not rank2 else [self.P, self.Q]
        for R in pts:
            assert R is not None and E.is_on(R) and E.Z(R) != 0, "punto no admitido"
        if rank2:
            assert self.P[0] != self.Q[0], "x(P) = x(Q): caso trivial"
        self.rank = 2 if rank2 else 1
        # el peso Omega(v) depende del rango (v = (i,) o (i,-1)): la cache se invalida
        self._wcache.clear()
        self.net = NetEvaluator(E, pts)
        self.A = chain_from_M(M, self.Y)
        self.Pp = division_polys(E, self.Y)
        if self.verbose:
            print("   n=%d a=%d d=%d g=%d B=%d Y=%d J*=%d | M=%d cadena=%s"
                  % (self.n, self.a, self.d, self.g, self.B, self.Y, self.Jstar,
                     M, self.A))

    # ---- (4.3): C_{c Y^h, v} por factorizacion
    def C_chain(self, v, b):
        E = self.E
        p = E.p
        Y = self.Y
        h = 0
        c = b
        while c % Y == 0:
            c //= Y
            h += 1
        assert c % 2 == 1 and 1 <= c <= Y, "b no es de la forma c Y^h"
        val = 1
        if c != 1:
            val = C_value(self.net, self._scale(v, Y ** h), c, self.Pp)
        for j in range(h):
            val = val * C_value(self.net, self._scale(v, Y ** j), Y, self.Pp) % p
        return val

    @staticmethod
    def _scale(v, k):
        return tuple(k * x for x in v)

    # ---- peso Omega(v) con cache
    def weight(self, i):
        if i in self._wcache:
            return self._wcache[i]
        E = self.E
        p = E.p
        v = (i,) if getattr(self, "rank", 1) == 1 else (i, -1)
        e = self.net.e1
        A = self.A
        t = len(A) - 1
        pv = {}
        for h in range(t + 1):
            Ahv = self._scale(v, A[h])
            pv[h] = self.net.W(tuple(c + d for c, d in zip(Ahv, e)))
        total = 0
        for j in range(t):
            b = A[j + 1] - A[j]
            Ct = self.C_chain(v, b)
            if Ct == 0:
                continue
            idx = self._scale(v, A[j + 1] + A[j])
            idx = tuple(c + 2 * d for c, d in zip(idx, e))
            term = Ct * self.net.W(idx) % p
            for h in range(t + 1):
                if h == j or h == j + 1:
                    continue
                ph = pv[h]
                term = term * ph % p * ph % p
            total = (total + term) % p
        self.nw += 1
        self._wcache[i] = total
        return total

    # ---- suma sobre la esfera  ||x||^2 = J  en dimension k0, centro C
    def sphere_sum(self, k0, C, J, want_terms=False):
        self.nq += 1
        B = self.B
        p = self.E.p
        total = 0
        terms = []
        for x in sphere_points(k0, J):
            i = C
            pw = 1
            for c in x:
                i += c * pw
                pw *= B
            w = self.weight(i)
            total = (total + w) % p
            if want_terms:
                terms.append((x, w))
        return (total, terms) if want_terms else total

    def allowed_J(self, k0):
        """Valores de J que admiten un representante balanceado (optimizacion)."""
        if self.full_J_range:
            return range(0, self.Jstar + 1)
        h = (self.B - 1) // 2
        out = []
        # normas al cuadrado de vectores en [-h,h]^{k0}
        norms = {0}
        for _ in range(k0):
            norms = {s + c * c for s in norms for c in range(-h, h + 1)}
        return sorted(norms)

    # ---- extraccion de digitos (Lema 4.1), a partir de una suma no nula
    def extract(self, k0, C, J):
        B = self.B
        x = [0] * k0
        for dd in range(k0 - 1, -1, -1):
            found = False
            r = isqrt(J)
            for c in range(-r, r + 1):
                J2 = J - c * c
                if J2 < 0:
                    continue
                C2 = C + c * B ** dd
                if self.sphere_sum(dd, C2, J2) != 0:
                    x[dd] = c
                    C, J = C2, J2
                    found = True
                    break
            if not found:
                return None, None
        return C, x

    # ---- orden por esferas (4.2, rama "Order")
    def order_by_spheres(self, M):
        """Devuelve (r, stats). Requiere que M anule P.  r = ord(P)."""
        E = self.E
        P = self.P
        self.prepare(M, rank2=False)
        small = 8 * self.a * self.B
        # 1. multiplos positivos hasta 8aB por adicion repetida
        R = None
        for k in range(1, small + 1):
            R = E.add(R, P)
            if R is None:
                return k, dict(path="enumeracion", lim=small, queries=0)
        # 2. esferas
        witnesses = []
        for k0 in range(1, self.a):
            Bk = self.B ** k0
            Amax = 8 * self.a * self.B + 1
            if self.restrict_centers:
                Amax = min(Amax, (2 * M + Bk) // Bk)
            for Ai in range(4 * self.a, Amax + 1):
                C = Ai * Bk
                if C - (Bk - 1) // 2 <= 0:
                    continue
                for J in self.allowed_J(k0):
                    if self.sphere_sum(k0, C, J) != 0:
                        w, x = self.extract(k0, C, J)
                        if w is not None and w % M != 0 or True:
                            if w is not None and E.mul(w, P) is None:
                                witnesses.append(w)
                if witnesses:
                    # el menor testigo hallado con este k0 ya determina r
                    break
            if witnesses:
                break
        if not witnesses:
            raise RuntimeError("sin testigo: revisar parametros")
        witnesses.sort()
        r = witnesses[0]
        assert E.mul(r, P) is None
        return r, dict(path="esferas", lim=small, queries=self.nq)

    # ---- logaritmo discreto por esferas (4.2, rama "Logarithm")
    def dlog_by_spheres(self, r, M, k0):
        """Q = [x]P, x in [0,r). Se usa el k0 ya conocido (4.2)."""
        E = self.E
        P, Q = self.P, self.Q
        p = E.p
        self.prepare(M, rank2=True)
        Bk = self.B ** k0
        Amax = -(-r // Bk)
        for Ai in range(0, Amax + 1):
            C = Ai * Bk
            for J in self.allowed_J(k0):
                s = self.sphere_sum(k0, C, J)
                if s != 0:
                    w, x = self.extract(k0, C, J)
                    if w is None:
                        continue
                    xr = w % r
                    if E.mul(xr, P) == Q:
                        return xr, dict(queries=self.nq)
        return None, dict(queries=self.nq)

    # ---- k0 optimo (4.2): mayor k0 < a con 8 a B^{k0} <= r
    def best_k0(self, r):
        k0 = 0
        for k in range(1, self.a):
            if 8 * self.a * self.B ** k <= r:
                k0 = k
        return k0


# --------------------------------------------------------- Pohlig-Hellman 2-block
def ph_digits(curve, P, Q, ell, r):
    """Digitos de Pohlig-Hellman (paper 4.1) para r = ell^b y Q in <P>.

    [ell^{b-1-j}](Q - [x_j]P) = [c_j]([ell^{b-1}]P),  x_{j+1} = x_j + ell^j c_j.
    """
    b = 0
    m = r
    while m % ell == 0:
        m //= ell
        b += 1
    assert m == 1
    base = curve.mul(r // ell, P)          # [ell^{b-1}]P, de orden ell
    x = 0
    for j in range(b):
        coef = r // ell ** (j + 1)
        L = curve.mul(coef, curve.add(Q, curve.neg(curve.mul(x, P))))
        # comparar L con [c](base), c = 0..ell-1
        cj = None
        U = None
        for c in range(ell):
            if U == L:
                cj = c
                break
            U = curve.add(U, base)
        if cj is None:
            return None
        x += cj * ell ** j
    return x % r if curve.mul(x, P) == Q else None


def solve(curve, P, Q, use_improvement=False, restrict_centers=True,
          verbose=False, full_J_range=False):
    """Logaritmo discreto completo con la estructura del paper.

    Bloque 2-primario por digitos de Pohlig-Hellman (4.1), bloque impar por esferas.
    use_improvement: ajusta n al tamano del bloque impar (mejora I1 del informe).
    """
    N = curve.npoints()
    e2, M = v2(N)
    r_full = curve.order_of(P)
    # ---- bloque 2-primario: parte 2 de ord(P)
    r2 = 1
    u = r_full // (r_full & -r_full)          # parte impar de ord(P)
    R = curve.mul(u, P)                       # componente 2-primaria
    if R is not None:
        T = R
        while T is not None:
            T = curve.add(T, T)
            r2 *= 2
    x2 = 0
    if e2 > 0 and r2 > 1:
        P2 = curve.mul(N // r2, P)
        Q2 = curve.mul(N // r2, Q) if Q is not None else None
        if Q2 is not None and Q2 is not None:
            x2 = ph_digits(curve, P2, Q2, 2, r2)
            if x2 is None:
                return None, dict(bloque2="ausente")
    # ---- bloque impar
    odd_r = r_full // r2
    r_odd = 1
    x_odd = 0
    if odd_r > 1:
        Po = curve.mul(r2, P)
        Qo = curve.mul(r2, Q) if Q is not None else None
        n_ov = None
        if use_improvement:
            n_ov = 3 + ceil(log2(odd_r)) if odd_r > 1 else None
        S = SphereSolver(curve, Po, Qo, n_override=n_ov, verbose=verbose,
                         restrict_centers=restrict_centers,
                         full_J_range=full_J_range)
        r_odd, st1 = S.order_by_spheres(M)
        assert r_odd == odd_r, "orden impar %d != %d" % (r_odd, odd_r)
        if Q is not None:
            k0 = S.best_k0(r_odd)
            x_odd, st2 = S.dlog_by_spheres(r_odd, M, k0)
            if x_odd is None:
                return None, dict(st1, **st2)
    # ---- CRT
    if r2 == 1:
        x = x_odd
    elif odd_r == 1:
        x = x2
    else:
        # x = x2 mod r2 , x = x_odd mod odd_r
        inv = pow(r2 % odd_r, -1, odd_r)
        t = (x_odd - x2) % odd_r * inv % odd_r
        x = x2 + r2 * t
    x %= r_full
    if Q is not None and curve.mul(x, P) != Q:
        return None, {}
    return x, {}


def solve_fast(curve, P, Q):
    """Version con el fallback del paper 4.2/10.5: si r <= 8 a B, enumeracion."""
    r = curve.order_of(P)
    n = 3 + ceil(log2(curve.p))
    prm = params(n)
    if r <= 8 * prm["a"] * prm["B"]:
        return curve.discrete_log(P, Q, r), {}
    return solve(curve, P, Q)
