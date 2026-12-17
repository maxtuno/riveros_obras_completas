# -*- coding: utf-8 -*-
"""Revision adversarial iteracion 3: huecos pendientes."""
from math import isqrt
import numpy as np

P = 1000000007
out = open("verify_a4_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def cols_h1(A, Jmax):
    """conteo por CLASE (longitud B) y, aparte, mapa de orbitas."""
    B = A * A + 1
    cur = {}
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        vv = v * v
        wmax = isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            d = cur.setdefault(j, {})
            d[z] = d.get(z, 0) + 1
    seen = bytearray(B)
    orb = [0] * B
    reps = []
    for z in range(B):
        if seen[z]:
            continue
        o = len(reps)
        reps.append(z)
        c = z
        while not seen[c]:
            seen[c] = 1
            orb[c] = o
            c = (A * c) % B
    m = len(reps)
    cols = {}
    for j, d in cur.items():
        v = np.zeros(m, dtype=np.int64)
        for z, c in d.items():
            v[orb[z]] += c            # conteo por clase (no por orbita)
        cols[j] = v
    return cols, m, B, reps, orb


def rango_y_span(cols, m, tgt=None, p=P):
    e = np.ones(m, dtype=np.int64) if tgt is None else tgt % p
    basis = []
    hist = {}
    JQ = None
    for j in sorted(cols):
        v = cols[j] % p
        for (piv, b) in basis:
            f = int(v[piv])
            if f:
                v = (v - f * b) % p
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = int(nz[0])
            v = (v * pow(int(v[piv]), p - 2, p)) % p
            for k, (p2, b) in enumerate(basis):
                f = int(b[piv])
                if f:
                    basis[k] = (p2, (b - f * v) % p)
            basis.append((piv, v))
            basis.sort(key=lambda t: t[0])
            f = int(e[piv])
            if f:
                e = (e - f * v) % p
        hist[j] = len(basis)
        if JQ is None and not e.any():
            JQ = j
    return JQ, hist, len(basis)


# ---------------------------------------------------------------- (1) A=18,22
say("(1) h=1, A=18 y 22: J_Q y denominador del certificado")
for A in (18, 22):
    B = A * A + 1
    Jmax = int(1.4 * B) + 20
    cols, m, BB, reps, orb = cols_h1(A, Jmax)
    JQ, hist, rk = rango_y_span(cols, m)
    # certificado racional en J=JQ
    js = [j for j in sorted(cols) if j <= JQ]
    ncol = len(js)
    M = np.stack([cols[j] for j in js], axis=1)
    R = np.concatenate([M % P, np.ones((m, 1), dtype=np.int64)], axis=1)
    row, piv = 0, []
    for c in range(ncol):
        pr = next((r for r in range(row, m) if R[r, c] % P), None)
        if pr is None:
            continue
        if pr != row:
            R[[row, pr]] = R[[pr, row]]
        R[row] = (R[row] * pow(int(R[row, c]), P - 2, P)) % P
        for r in range(m):
            if r != row and R[r, c]:
                R[r] = (R[r] - int(R[r, c]) * R[row]) % P
        piv.append((row, c))
        row += 1
    sol = np.zeros(ncol, dtype=np.int64)
    for (r, c) in piv:
        sol[c] = R[r, ncol]

    def rac(x, Bnd=10 ** 6):
        r0, r1, t0, t1 = P, int(x) % P, 0, 1
        while r1 > Bnd:
            q = r0 // r1
            r0, r1 = r1, r0 - q * r1
            t0, t1 = t1, t0 - q * t1
        if abs(t1) > Bnd:
            return None
        return (-r1, -t1) if t1 < 0 else (r1, t1)
    fr = [rac(int(sol[i])) for i in range(ncol)]
    enteros = all(x is not None and x[1] == 1 for x in fr)
    say("   A=%d B=%d m=%d J_Q=%s rango(J_Q)=%d  solucion entera: %s"
        % (A, B, m, JQ, hist[JQ], enteros))

# ------------------------------------------------------- (2) A=24: 338/125/484
say("")
say("(2) A=24: rango en J_Q=338, J_sat y comprobaciones del hallazgo (c)")
A, B = 24, 577
m = (B + 3) // 4
cols, mm, BB, reps, orb = cols_h1(A, 520)
JQ, hist, rk = rango_y_span(cols, mm)
say("   m=(B+3)/4=%d  J_Q=%s  rango(J_Q)=%s" % (m, JQ, hist[JQ]))
Jsat = next((j for j, r in hist.items() if r == m), None)
say("   J_sat = %s   (A-2)^2 = %d" % (Jsat, (A - 2) ** 2))
say("   rango(J_sat-1)=%s" % (hist.get(Jsat - 1) if Jsat else None))

# ------------------------------------------- (3) J_Q/J* en 76<=A<=112 (muestra)
say("")
say("(3) recuento independiente de J_Q en algunos A de [76,112]")
for A in (76, 92, 100):
    B = A * A + 1
    Jmax = int(1.1 * B) + 50
    cols, mm, BB, reps, orb = cols_h1(A, Jmax)
    JQ, hist, rk = rango_y_span(cols, mm)
    say("   A=%d B=%d -> J_Q=%s (rango %d)" % (A, B, JQ, rk))
out.close()
