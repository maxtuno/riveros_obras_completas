"""Aritmetica exacta en F_p y curvas de Weierstrass largas.

Convenciones del paper (Zhang, "Elliptic Curve Discrete Logarithms in L[1/2] Time", 16-12-2026):
  E: y^2 + a1 xy + a3 y = x^3 + a2 x^2 + a4 x + a6     (1.1)
  L(x) = a1 x + a3 ,  N(x) = x^3 + a2 x^2 + a4 x + a6
  Z(R) = 2 y + L(x)     (solo para puntos afines; Z != 0 <=> [2]R != O)
  O se representa por None.

Solo campos primos p > 3 (suficiente para todos los ejemplos verificables del paper).
"""

from __future__ import annotations


class Curve:
    __slots__ = ("p", "a1", "a2", "a3", "a4", "a6")

    def __init__(self, p: int, a1=0, a2=0, a3=0, a4=0, a6=0):
        if p <= 3:
            raise ValueError("solo p > 3")
        self.p = p
        self.a1 = a1 % p
        self.a2 = a2 % p
        self.a3 = a3 % p
        self.a4 = a4 % p
        self.a6 = a6 % p

    # ---------- invariantes ----------
    def b2(self):
        p = self.p
        return (self.a1 * self.a1 + 4 * self.a2) % p

    def b4(self):
        p = self.p
        return (2 * self.a4 + self.a1 * self.a3) % p

    def b6(self):
        p = self.p
        return (self.a3 * self.a3 + 4 * self.a6) % p

    def b8(self):
        p = self.p
        return (self.a1 * self.a1 * self.a6 + 4 * self.a2 * self.a6
                - self.a1 * self.a3 * self.a4 + self.a2 * self.a3 * self.a3
                - self.a4 * self.a4) % p

    def discriminant(self):
        p = self.p
        b2, b4, b6, b8 = self.b2(), self.b4(), self.b6(), self.b8()
        d = (-b2 * b2 * b8 - 8 * b4 ** 3 - 27 * b6 ** 2 + 9 * b2 * b4 * b6) % p
        return d

    def is_smooth(self):
        return self.discriminant() != 0

    # ---------- funciones basicas ----------
    def L(self, x):
        return (self.a1 * x + self.a3) % self.p

    def N(self, x):
        p = self.p
        return (x ** 3 + self.a2 * x * x + self.a4 * x + self.a6) % p

    def Z(self, P):
        x, y = P
        return (2 * y + self.L(x)) % self.p

    def is_on(self, P):
        if P is None:
            return True
        x, y = P
        p = self.p
        return (y * y + self.L(x) * y - self.N(x)) % p == 0

    def neg(self, P):
        if P is None:
            return None
        x, y = P
        return (x, (-y - self.L(x)) % self.p)

    def add(self, P, Q):
        p = self.p
        if P is None:
            return Q
        if Q is None:
            return P
        x1, y1 = P
        x2, y2 = Q
        if x1 == x2:
            if (y1 + y2 + self.L(x1)) % p == 0:
                return None
            # duplicar
            num = (3 * x1 * x1 + 2 * self.a2 * x1 + self.a4 - self.a1 * y1) % p
            den = (2 * y1 + self.a1 * x1 + self.a3) % p
            lam = num * pow(den, -1, p) % p
            nu = ((-x1 ** 3 + self.a4 * x1 + 2 * self.a6 - self.a3 * y1) % p) * pow(den, -1, p) % p
        else:
            lam = (y2 - y1) * pow((x2 - x1) % p, -1, p) % p
            nu = (y1 * x2 - y2 * x1) * pow((x2 - x1) % p, -1, p) % p
        x3 = (lam * lam + self.a1 * lam - self.a2 - x1 - x2) % p
        y3 = (-(lam + self.a1) * x3 - nu - self.a3) % p
        return (x3, y3)

    def mul(self, k, P):
        if k < 0:
            return self.mul(-k, self.neg(P))
        R = None
        Q = P
        while k:
            if k & 1:
                R = self.add(R, Q)
            Q = self.add(Q, Q)
            k >>= 1
        return R

    # ---------- enumeracion (solo para p pequeno) ----------
    def points(self):
        p = self.p
        pts = [None]
        for x in range(p):
            rhs = self.N(x)
            for y in range(p):
                if (y * y + self.L(x) * y) % p == rhs:
                    pts.append((x, y))
        return pts

    def npoints(self):
        p = self.p
        n = 1
        for x in range(p):
            for y in range(p):
                if (y * y + self.L(x) * y - self.N(x)) % p == 0:
                    n += 1
        return n

    def order_of(self, P):
        """Orden exacto de P por enumeracion (sustituye a Schoof en instancias pequenas)."""
        if P is None:
            return 1
        Q = P
        k = 1
        while Q is not None:
            Q = self.add(Q, P)
            k += 1
        return k

    def discrete_log(self, P, Q, r):
        """Logaritmo discreto i en [0, r) con [i]P = Q, por barrido directo."""
        R = None
        for i in range(r):
            if R == Q:
                return i
            R = self.add(R, P)
        return None
