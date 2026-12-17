# -*- coding: utf-8 -*-
"""Revision adversarial, parte 1: fuerza bruta desde la definicion.

  m(z)  = min{N(g) : phi(g) = z},  M(A) = max_z m(z),
  phi(v+iw) = v + A w  mod B,  B = A^2+1.

Comprobaciones:
  (1) M(A) frente a ((A-1)^2+1)/2  y frente a floor(B/2), A par 2..300
  (2) numero de orbitas = (B+3)/4  (enumeracion directa de la accion de U)
  (3) N2(313), N2(178^2), N2(176^2), m(180)
Salida: verify_a1_out.txt
"""
from math import isqrt

out = open("verify_a1_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def M_bruta(A, Jmax=None):
    """max_z min{N(g):phi(g)=z} por enumeracion de la bola; None si algun z no se alcanza."""
    B = A * A + 1
    if Jmax is None:
        Jmax = B // 2 + 4
    INF = 1 << 60
    best = [INF] * B
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        vv = v * v
        wmax = isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            if j < best[z]:
                best[z] = j
    if max(best) == INF:
        return None
    return max(best)


def M_formula(A):
    return ((A - 1) ** 2 + 1) // 2


def orbitas(A):
    B = A * A + 1
    seen = set()
    orb = []
    for z in range(B):
        if z in seen:
            continue
        o = []
        for mul in (1, A, -1, -A):
            o.append((mul * z) % B)
        for x in o:
            seen.add(x)
        orb.append(o)
    return orb


def N2_directo(J):
    ok = bytearray(J + 1)
    R = isqrt(J)
    for v in range(R + 1):
        vv = v * v
        for w in range(isqrt(J - vv) + 1):
            ok[vv + w * w] = 1
    return sum(ok)


# ---------------------------------------------------------------- (1) y (2)
say("(1) M(A) por fuerza bruta frente a ((A-1)^2+1)/2 = ceil(B/2-sqrt(B)+1/2) y a floor(B/2)")
say("%5s %8s %10s %10s %10s %8s %s" %
    ("A", "B", "M_bruta", "(A-1)^2+1)/2", "floor(B/2)", "B^1/2", "ok"))
malos = 0
tot = 0
for A in range(2, 301, 2):
    B = A * A + 1
    M = M_bruta(A)
    tot += 1
    ok = (M == M_formula(A)) and M <= B // 2
    if not ok:
        malos += 1
    if A <= 40 or A in (100, 200, 300):
        say("%5d %8d %10s %10d %10d %8d %s" %
            (A, B, str(M), M_formula(A), B // 2, isqrt(B), "si" if ok else "NO"))
say("    casos %d, discrepancias con la formula: %d" % (tot, malos))
say("    identidad aritmetica: ((A-1)^2+1)/2 = (B+1)/2 - isqrt(B) = ceil(B/2-sqrt(B)+1/2)")
say("    (porque A^2 < B < (A+1)^2 y sqrt(B) es irracional)")

say("")
say("(2) orbitas de U={1,A,-1,-A} en Z/B y en (Z/B)^2")
for A in (2, 4, 6, 8, 10, 12):
    B = A * A + 1
    o = orbitas(A)
    tam = sorted(set(len(set(x)) for x in o))
    say("    A=%d h=1: B=%d  orbitas=%d  (B+3)/4=%d  %s   tamanos=%s" %
        (A, B, len(o), (B + 3) // 4,
         "ok" if len(o) == (B + 3) // 4 else "NO", tam))
for A in (2, 4):
    B = A * A + 1
    N = B * B
    reps = set()
    seen = set()
    for code in range(N):
        if code in seen:
            continue
        z1, z2 = divmod(code, B)
        img = set()
        for mul in (1, A, -1, -A):
            img.add((((mul * z1) % B) * B + (mul * z2) % B))
        seen |= img
        reps.add(min(img))
    say("    A=%d h=2: B^2=%d  orbitas=%d  (B^2+3)/4=%d  %s" %
        (A, N, len(reps), (N + 3) // 4, "ok" if len(reps) == (N + 3) // 4 else "NO"))

# ---------------------------------------------------------------- (3) N2
say("")
say("(3) conteos de sumas de dos cuadrados")
for J in (176 ** 2, 178 ** 2, 313):
    say("    N2(%d) = %d" % (J, N2_directo(J)))
say("    m(180) = (180^2+1+3)/4 = %d ; m(178) = %d" %
    ((180 * 180 + 1 + 3) // 4, (178 * 178 + 1 + 3) // 4))
out.close()
