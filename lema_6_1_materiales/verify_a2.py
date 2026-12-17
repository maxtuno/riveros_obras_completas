# -*- coding: utf-8 -*-
"""Revision adversarial, parte 2: algebra lineal exacta/modular independiente.

  * A=24, J=313: rango(A=24) y relacion a_313 = a_242 + a_288 en TODAS las clases
  * J_Q(A,1) para varios A (eliminacion mod p, p = 2^31-1)
  * obstrucciones modulo 2 y 3 en A=32 y A=40  ->  J_Z > J_Q
  * J_Q(A,h) para h >= 2  (conteo por clase, sin compresion por orbitas)
  * J*(A) frente a la lista del documento

Salida: verify_a2_out.txt
"""
import sys
from math import isqrt
import numpy as np

P = 2147483647          # primo distinto del usado en las corridas originales
out = open("verify_a2_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def cols_h(A, h, Jmax):
    """dict j -> vector de conteo por CLASE (longitud B^h)."""
    B = A * A + 1
    N = B ** h
    per = {}
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        vv = v * v
        wmax = isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            d = per.setdefault(j, {})
            d[z] = d.get(z, 0) + 1
    cur = {j: np.bincount(np.array(list(d.keys())), weights=np.array(list(d.values())),
                          minlength=B).astype(np.int64)
           for j, d in per.items()}
    a1 = cur
    for _ in range(2, h + 1):
        nxt = {}
        for j1 in sorted(cur):
            for j2 in sorted(a1):
                j = j1 + j2
                if j > Jmax:
                    continue
                t = np.outer(cur[j1], a1[j2]).ravel()
                if j in nxt:
                    nxt[j] = nxt[j] + t
                else:
                    nxt[j] = t
        cur = nxt
    return cur


def span_contains(cols, m, J, target, p):
    basis = []
    for j in sorted(cols):
        if j > J:
            break
        v = cols[j] % p
        for (piv, b) in basis:
            f = int(v[piv])
            if f:
                v = (v - f * b) % p
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = int(nz[0])
            basis.append((piv, (v * pow(int(v[piv]), -1, p)) % p))
            basis.sort(key=lambda t: t[0])
    e = target % p
    for (piv, b) in basis:
        f = int(e[piv])
        if f:
            e = (e - f * b) % p
    return not e.any(), len(basis)


def JQ_algebraico(cols, m, target, p=P):
    """menor J con target in span (mod p); devuelve (J, rango_total)."""
    ones = target % p
    basis = []
    res = None
    for j in sorted(cols):
        v = cols[j] % p
        for (piv, b) in basis:
            f = int(v[piv])
            if f:
                v = (v - f * b) % p
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = int(nz[0])
            basis.append((piv, (v * pow(int(v[piv]), -1, p)) % p))
            basis.sort(key=lambda t: t[0])
        e = ones.copy()
        for (piv, b) in basis:
            f = int(e[piv])
            if f:
                e = (e - f * b) % p
        if not e.any():
            res = j
            break
    return res, len(basis)


def N2pref(Jmax):
    ok = bytearray(Jmax + 1)
    R = isqrt(Jmax)
    for v in range(R + 1):
        vv = v * v
        for w in range(isqrt(Jmax - vv) + 1):
            ok[vv + w * w] = 1
    pref = [0] * (Jmax + 1)
    c = 0
    for j in range(Jmax + 1):
        c += ok[j]
        pref[j] = c
    return pref


# =============================================================== (A) A=24
say("(A) A=24, B=577, m=145")
A, B = 24, 577
c = cols_h(A, 1, 313)
m = B
say("    rango(J=312) = %d ; rango(J=313) = %d" %
    (span_contains(c, m, 312, np.zeros(m, dtype=np.int64), P)[1],
     span_contains(c, m, 313, np.zeros(m, dtype=np.int64), P)[1]))
a313 = c.get(313)
a242 = c.get(242)
a288 = c.get(288)
todos = np.all(a313 == a242 + a288)
say("    a_313 == a_242 + a_288 en las 577 clases: %s" % todos)
say("    soportes: |a_313|=%d |a_242|=%d |a_288|=%d  (max a_313=%d)"
    % (int((a313 > 0).sum()), int((a242 > 0).sum()), int((a288 > 0).sum()), int(a313.max())))
nz313 = np.nonzero(a313)[0]
say("    clases con a_313>0: %s -> valores %s" %
    (list(map(int, nz313)), [int(a313[z]) for z in nz313]))

# =============================================================== (B) J_Q(A,1)
say("")
say("(B) J_Q(A,1) con eliminacion mod p (p=%d), todas las clases" % P)
for A in (10, 14, 24, 26, 32, 40):
    B = A * A + 1
    Jmax = int(1.35 * B) + 20
    c = cols_h(A, 1, Jmax)
    tgt = np.ones(B, dtype=np.int64)
    J, rk = JQ_algebraico(c, B, tgt)
    say("    A=%2d B=%4d J_Q=%s  (rango al final %d)" % (A, B, J, rk))

# =============================================================== (C) mod p
say("")
say("(C) obstrucciones modulo p (clases, sin compresion)")
for A, J, ps in ((32, 745, (2, 3, 5)), (40, 1201, (2, 3, 5)),
                 (8, 98, (2, 3, 5, 7)), (6, 40, (2, 3, 5))):
    h = 2 if A in (8, 6) and J in (98, 40) else 1
    B = A * A + 1
    N = B ** h
    c = cols_h(A, h, J)
    tgt = np.ones(N, dtype=np.int64)
    res = {}
    for p in ps:
        ok, rk = span_contains(c, N, J, tgt, p)
        res[p] = ok
    say("    (A=%d,h=%d,J=%d) 1 in span mod p ? %s" % (A, h, J, res))

# =============================================================== (D) h >= 2
say("")
say("(D) J_Q(A,h) para h>=2 (conteo por clase, sin orbitas)")
for (A, h, Jmax) in ((2, 3, 12), (2, 5, 12), (2, 7, 12), (4, 3, 40), (4, 4, 55),
                     (6, 2, 50), (8, 2, 110)):
    B = A * A + 1
    N = B ** h
    if N > 400000:
        say("    (A=%d,h=%d) B^h=%d omitido" % (A, h, N))
        continue
    c = cols_h(A, h, Jmax)
    tgt = np.ones(N, dtype=np.int64)
    J, rk = JQ_algebraico(c, N, tgt)
    say("    (A=%d,h=%d) B^h=%d  J_Q=%s" % (A, h, N, J))

# =============================================================== (E) J*
say("")
say("(E) J*(A) = min{J : N2(J) >= (B+3)/4} (criba directa)")
pref = N2pref(60000)
for A in (14, 26, 28, 30, 32, 36, 40, 76, 84, 92, 100, 104, 108, 110, 112):
    B = A * A + 1
    m = (B + 3) // 4
    lo, hi = 0, 60000
    while lo < hi:
        mid = (lo + hi) // 2
        if pref[mid] >= m:
            hi = mid
        else:
            lo = mid + 1
    say("    A=%3d m=%4d J*=%6d  N2(J*)=%d" % (A, m, lo, pref[lo]))
out.close()
