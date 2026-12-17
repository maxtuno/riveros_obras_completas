# -*- coding: utf-8 -*-
"""Revision adversarial ronda 2: verificacion numerica de TODAS las tablas del documento.

Comprueba:
  (1) J*(A) y N2 para A=14,26,28,30,36,40,76..112,160,178,180,200,300,400,1000
  (2) J_Q(A,1) para A=48 y 64 (no verificados aun)
  (3) deficit (B-J_Q)/sqrt(B) para A=2..64
  (4) algoritmo voraz: no termina para A en {12,16,24,32,40,48}
  (5) cocientes J_Q/m2 en h=2 y la media
  (6) J_Q/hM(A) en h=2
Salida: verify_a3_out.txt
"""
import math
from math import isqrt
import numpy as np

out = open("verify_a3_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


# ------------------------------------------------------------- criba N2
def n2_prefijo(N):
    ok = bytearray(N + 1)
    R = isqrt(N)
    for v in range(R + 1):
        vv = v * v
        for w in range(isqrt(N - vv) + 1):
            ok[vv + w * w] = 1
    pref = [0] * (N + 1)
    c = 0
    for n in range(N + 1):
        c += ok[n]
        pref[n] = c
    return pref


NMAX = 1_300_000
say("criba de sumas de dos cuadrados hasta %d ..." % NMAX)
PREF = n2_prefijo(NMAX)
say("N2(%d) = %d" % (NMAX, PREF[NMAX]))


def Jstar(A):
    B = A * A + 1
    m = (B + 3) // 4
    lo, hi = 0, NMAX
    while lo < hi:
        mid = (lo + hi) // 2
        if PREF[mid] >= m:
            hi = mid
        else:
            lo = mid + 1
    return lo


say("")
say("(1) J*(A) = min J con N2(J) >= (B+3)/4")
casos = [14, 26, 28, 30, 36, 40, 76, 84, 92, 100, 104, 108, 110, 112,
         160, 178, 180, 200, 300, 400, 1000]
for A in casos:
    B = A * A + 1
    m = (B + 3) // 4
    J = Jstar(A)
    say("   A=%4d B=%8d m=%8d J*=%9d  N2(J*)=%8d  J*/B=%.4f"
        % (A, B, m, J, PREF[J], J / B))
say("   N2 alrededor del cruce de A=178/180:")
for J in range(31688, 31700):
    say("     J=%d  N2=%d" % (J, PREF[J]))
say("   m(178)=%d  m(180)=%d" % ((178 ** 2 + 1 + 3) // 4, (180 ** 2 + 1 + 3) // 4))

# ------------------------------------------------------------- J_Q h=1
say("")
say("(2) J_Q(A,1) para A=48 y 64 (eliminacion incremental, P=10^9+7)")


def cols_h1(A, Jmax):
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
    # orbitas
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
            v[orb[z]] += c
        cols[j] = v
    return cols, m, B


def JQ_h1(A, Jmax, P=1000000007):
    cols, m, B = cols_h1(A, Jmax)
    e = np.ones(m, dtype=np.int64)
    basis = []
    for j in sorted(cols):
        v = cols[j] % P
        for (piv, b) in basis:
            f = int(v[piv])
            if f:
                v = (v - f * b) % P
        nz = np.nonzero(v)[0]
        if len(nz):
            piv = int(nz[0])
            v = (v * pow(int(v[piv]), P - 2, P)) % P
            for k, (p2, b) in enumerate(basis):
                f = int(b[piv])
                if f:
                    basis[k] = (p2, (b - f * v) % P)
            basis.append((piv, v))
            basis.sort(key=lambda t: t[0])
            f = int(e[piv])
            if f:
                e = (e - f * v) % P
        if not e.any():
            return j, len(basis)
    return None, len(basis)


for A in (48, 64):
    B = A * A + 1
    J, rk = JQ_h1(A, int(1.05 * B) + 50)
    say("   A=%d B=%d -> J_Q=%s (rango %d)  J_Q/B=%.3f" % (A, B, J, rk, J / B))

# ------------------------------------------------------------- deficit
say("")
say("(3) deficit normalizado (B-J_Q)/sqrt(B)")
JQ1 = {2: 1, 4: 5, 6: 13, 8: 29, 10: 41, 12: 73, 14: 97, 16: 136, 20: 218,
       24: 338, 32: 745, 40: 1201, 48: 1889, 64: 3425}
vals16 = []
for A, J in sorted(JQ1.items()):
    B = A * A + 1
    d = (B - J) / math.sqrt(B)
    say("   A=%3d J_Q=%5d  (B-J)/sqrt(B)=%.3f" % (A, J, d))
    if A >= 16:
        vals16.append(d)
say("   media A>=16: %.3f   min %.3f  max %.3f" %
    (sum(vals16) / len(vals16), min(vals16), max(vals16)))

# ------------------------------------------------------------- voraz
say("")
say("(4) algoritmo voraz (aceptar la esfera j si es disjunta de las previas)")
for A in (8, 12, 16, 24, 32, 40, 48):
    B = A * A + 1
    Jmax = B  # recorrer hasta B
    cur, m, BB = cols_h1(A, Jmax)
    # cubierto: vector de conteo por orbita (peso 4 salvo la orbita de 0)
    acc = {}
    tot = 0
    for j in sorted(cur):
        d = cur[j]
        # disjunta si no toca ninguna clase ya cubierta
        if any(z in acc for z in d):
            continue
        for z, c in d.items():
            acc[z] = c
            tot += c
        if tot >= B:
            break
    say("   A=%2d B=%5d  suma r2 aceptada=%d  cubre=%s" % (A, B, tot, tot >= B))

# ------------------------------------------------------------- cocientes h=2
say("")
say("(5) h=2: cocientes")
h2 = {2: 2, 4: 10, 6: 40, 8: 98, 10: 248, 12: 466, 14: 878, 16: 1472}
r = []
for A, J in sorted(h2.items()):
    B = A * A + 1
    m2 = (B * B + 3) // 4
    q = J / m2
    r.append((A, q))
    say("   A=%2d J=%5d m2=%6d J/m2=%.4f J/(2B)=%.3f J/(2B sqrt ln2B)=%.3f"
        % (A, J, m2, q, J / (2 * B), J / (2 * B * math.sqrt(math.log(2 * B)))))
sub = [q for A, q in r if A >= 8]
say("   8<=A<=16: J/m2 en [%.4f, %.4f], media %.4f" % (min(sub), max(sub), sum(sub) / len(sub)))
allq = [q for A, q in r if A >= 6]
say("   6<=A<=16: min %.4f max %.4f media %.4f" % (min(allq), max(allq), sum(allq) / len(allq)))

# ------------------------------------------------------------- J_Q/(hM)
say("")
say("(6) h=2: J_Q/(h M(A))")
for A, J in sorted(h2.items()):
    M = ((A - 1) ** 2 + 1) // 2
    say("   A=%2d J=%5d 2M(A)=%5d  J/(2M)=%.3f" % (A, J, 2 * M, J / (2 * M)))
out.close()
