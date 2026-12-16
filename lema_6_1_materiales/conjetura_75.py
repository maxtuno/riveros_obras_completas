"""Obstrucción de conteo y umbral de dimensión para la Conjetura 7.5 (J_Q <= c h B).

Hechos:
  * h=1: a_j(z) = 0 si j no es suma de dos cuadrados, luego
        rango{a_j : j <= J} <= N2(J) = #{j <= J : j = u^2+v^2}.
  * las ecuaciones independientes son m = (B+3)/4   (B = A^2+1, A par, Lema 5.2).
  * J*(A) := min{J : N2(J) >= m}.  Como rango <= N2(J), J_sat(A) >= J*(A).

Modos:
  chico         J_Q(A,1) para A <= 24  (validacion contra lo publicado)
  obstruccion   N2((A-2)^2) frente a m   (refuta la Conjetura 6.1)
  grande A0 A1  J_Q(A,1), J* y cocientes; escribe con flush (se puede cortar)

Salidas: conjetura_75_<modo>.txt
"""
from math import isqrt
import sys
import time
import numpy as np

P = 1000000007
MODO = sys.argv[1] if len(sys.argv) > 1 else "chico"

# reanudable: leer las filas previas ANTES de truncar el fichero de salida
PREV = {}
if MODO == "grande":
    import os
    if os.path.exists("conjetura_75_grande.txt"):
        for _l in open("conjetura_75_grande.txt", encoding="utf-8"):
            _p = _l.split()
            if _p and _p[0].isdigit() and len(_p) == 9:
                PREV[int(_p[0])] = _p

out = open("conjetura_75_%s.txt" % MODO, "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def orbits(A):
    B = A * A + 1
    vis = bytearray(B)
    orb_of = [0] * B
    reps = []
    for z in range(B):
        if vis[z]:
            continue
        o = len(reps)
        reps.append(z)
        c = z
        while not vis[c]:
            vis[c] = 1
            orb_of[c] = o
            c = (A * c) % B
    return orb_of, reps, B


def shell_vectors(A, Jmax):
    """a_j sobre las orbitas, para todo j <= Jmax."""
    orb_of, reps, B = orbits(A)
    m = len(reps)
    R = isqrt(Jmax)
    shells = {}
    for v in range(-R, R + 1):
        vv = v * v
        if vv > Jmax:
            continue
        wmax = isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            o = orb_of[z]
            d = shells.get(j)
            if d is None:
                d = {}
                shells[j] = d
            d[o] = d.get(o, 0) + 1
    vecs = {}
    for j, d in shells.items():
        vec = np.zeros(m, dtype=np.int64)
        for o, c in d.items():
            vec[o] = c
        vecs[j] = vec
    return vecs, m, B


def JQ(A, Jmax, tiempo_limite=None):
    t0 = time.time()
    vecs, m, B = shell_vectors(A, Jmax)
    ones = np.ones(m, dtype=np.int64)
    basis = []
    rk = 0
    JQv = None
    for j in sorted(vecs.keys()):
        if tiempo_limite and time.time() - t0 > tiempo_limite:
            break
        v = vecs[j].copy()
        for (p, b) in basis:
            f = int(v[p])
            if f:
                v -= f * b
                v %= P
        nz = np.nonzero(v)[0]
        if len(nz):
            p = int(nz[0])
            inv = pow(int(v[p]), P - 2, P)
            v = (v * inv) % P
            basis.append((p, v))
            basis.sort(key=lambda t: t[0])
            rk += 1
            e = ones.copy()
            for (p2, b2) in basis:
                f = int(e[p2])
                if f:
                    e -= f * b2
                    e %= P
            if not e.any():
                JQv = j
                break
    return JQv, rk, m, B


def N2_lista(J):
    ok = bytearray(J + 1)
    R = isqrt(J)
    for v in range(0, R + 1):
        vv = v * v
        for w in range(0, isqrt(J - vv) + 1):
            ok[vv + w * w] = 1
    return [j for j in range(J + 1) if ok[j]]


def main():
    if MODO == "chico":
        say("J_Q(A,1) (nivel Q) para A par <= 24; validacion contra lo publicado")
        say("%4s %6s %6s %8s %8s %8s" % ("A", "B", "m", "J_Q", "J_Q/B", "rango"))
        for A in [4, 6, 8, 10, 12, 16, 20, 24]:
            B = A * A + 1
            J, rk, m, Bx = JQ(A, int(1.2 * B) + 10)
            say("%4d %6d %6d %8s %8s %8d" %
                (A, B, m, str(J), ("%.3f" % (J / B)) if J else "-", rk))
    elif MODO == "obstruccion":
        from n2_sieve import n2_indicator
        JJ = 40000
        ok = n2_indicator(JJ)
        pref = [0] * (JJ + 1)
        c = 0
        for n in range(JJ + 1):
            c += ok[n]
            pref[n] = c
        say("Conjetura 6.1 (saturacion): se predice J_sat = (A-2)^2.")
        say("Como rango{a_j : j <= J} <= N2(J), falla si N2((A-2)^2) < m = (B+3)/4.")
        say("%4s %8s %8s %9s %9s %6s" % ("A", "B", "m", "J=(A-2)^2", "N2(J)", "N2<m"))
        for A in [160, 170, 176, 178, 180, 200, 240, 300]:
            B = A * A + 1
            m = (B + 3) // 4
            J = (A - 2) ** 2
            n2 = pref[J] if J <= JJ else -1
            say("%4d %8d %8d %9d %9d %6s" %
                (A, B, m, J, n2, "SI" if (n2 >= 0 and n2 < m) else "no"))
    elif MODO == "grande":
        from n2_sieve import n2_indicator
        A0 = int(sys.argv[2])
        A1 = int(sys.argv[3])
        Jmaxf = float(sys.argv[4]) if len(sys.argv) > 4 else 1.15
        # reanudable: conserva las filas ya escritas (por A) de este mismo fichero
        import os
        filas = dict(PREV)

        def volcar():
            with open("conjetura_75_grande.txt", "w", encoding="utf-8") as g:
                g.write("J_Q(A,1) frente al umbral de dimension J* = min{J : N2(J) >= (B+3)/4}\n")
                g.write("A par; Jmax = 1.15 B; N2 por criba de sumas de dos cuadrados\n")
                g.write("%4s %8s %6s %9s %8s %8s %9s %8s %8s\n"
                        % ("A", "B", "m", "J_Q", "J_Q/B", "N2(J_Q)", "J*", "J_Q/J*", "J*/B"))
                for k in sorted(filas):
                    g.write("%4s %8s %6s %9s %8s %8s %9s %8s %8s\n" % tuple(filas[k]))
        say("J_Q(A,1) frente al umbral de dimension J* = min{J : N2(J) >= (B+3)/4}")
        say("A en [%d,%d], Jmax = %.2f B   (reanudable: conserva filas previas)" % (A0, A1, Jmaxf))
        say("%4s %8s %6s %9s %8s %8s %9s %8s %8s" %
            ("A", "B", "m", "J_Q", "J_Q/B", "N2(J_Q)", "J*", "J_Q/J*", "J*/B"))
        NN = int(Jmaxf * (A1 * A1 + 1)) + 200
        ok = n2_indicator(NN)
        pref = [0] * (NN + 1)
        c = 0
        for n in range(NN + 1):
            c += ok[n]
            pref[n] = c

        def Jstar_of(m):
            if pref[NN] < m:
                return None
            lo, hi = 0, NN
            while lo < hi:
                mid = (lo + hi) // 2
                if pref[mid] >= m:
                    hi = mid
                else:
                    lo = mid + 1
            return lo
        for A in range(A0, A1 + 1, 2):
            B = A * A + 1
            m = (B + 3) // 4
            Jlim = int(Jmaxf * B) + 20
            J, rk, mx, Bx = JQ(A, Jlim, tiempo_limite=200)
            n2 = pref[J] if J else 0
            Js = Jstar_of(m)
            say("%4d %8d %6d %9s %8s %8d %9s %8s %8s" %
                (A, B, m, str(J), ("%.3f" % (J / B)) if J else "-", n2,
                 str(Js), ("%.3f" % (J / Js)) if (J and Js) else "-",
                 ("%.3f" % (Js / B)) if Js else "-"))
            filas[A] = [str(A), str(B), str(m), str(J),
                        ("%.3f" % (J / B)) if J else "-", str(n2), str(Js),
                        ("%.3f" % (J / Js)) if (J and Js) else "-",
                        ("%.3f" % (Js / B)) if Js else "-"]
            volcar()
    out.close()


if __name__ == "__main__":
    main()
