# -*- coding: utf-8 -*-
"""Direccion de generacion para h=1 (Conjetura 7.6).

Herramientas exactas (mod P, aritmetica entera; P primo > cualquier entero usado):
  M(O)          = min{N(g) : phi(g) en O}      ("norma minima de la orbita")
  n_J           = #{O : M(O) <= J}
  rango(J)      = rango de {a_j : j <= J}  en Fun(orbitas)   (eliminacion incremental)
  N2(J)         = #{j <= J : j = u^2+v^2}

Cotas elementales:  rango(J) <= min(N2(J), n_J).
Conjetura de generacion (C_gen): rango(J) = min(N2(J), n_J) para todo J.

Modos:
  perfil   A            rango, N2, n_J, formula; y dependencias explicitas
  barrido  A0 A1        resumen: min(J: rango=m) frente a J*, y fallo de la formula
  cubierta A0 A1        M(A) frente a ceil(B/2 - sqrt(B) + 1/2)

Salida: gen_h1_<modo>.txt
"""
import sys
import math
import numpy as np

P = 1000000007
MODO = sys.argv[1] if len(sys.argv) > 1 else "perfil"
out = open("gen_h1_%s.txt" % MODO, "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def orbitas(A):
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


def enumerar(A, Jmax):
    """todas las g in Z[i] con N(g) <= Jmax: (j, z, o) como arrays."""
    orb_of, reps, B = orbitas(A)
    R = math.isqrt(Jmax)
    js, zs, os_ = [], [], []
    for v in range(-R, R + 1):
        vv = v * v
        wmax = math.isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            js.append(j)
            zs.append(z)
            os_.append(orb_of[z])
    return np.array(js, dtype=np.int64), np.array(zs, dtype=np.int64), \
        np.array(os_, dtype=np.int64), orb_of, reps, B


def mins_orbita(A, Jmax):
    js, zs, os_, orb_of, reps, B = enumerar(A, Jmax)
    m = len(reps)
    M = np.full(m, np.iinfo(np.int64).max, dtype=np.int64)
    np.minimum.at(M, os_, js)
    return M, m, B, (js, zs, os_)


def N2_prefijo(Jmax):
    ok = bytearray(Jmax + 1)
    R = math.isqrt(Jmax)
    for v in range(0, R + 1):
        vv = v * v
        for w in range(0, math.isqrt(Jmax - vv) + 1):
            ok[vv + w * w] = 1
    pref = [0] * (Jmax + 1)
    c = 0
    for j in range(Jmax + 1):
        c += ok[j]
        pref[j] = c
    return pref


def rango_por_J(A, Jmax, parar_en_lleno=False):
    """devuelve (lista (j, rango), J_lleno) con eliminacion incremental mod P."""
    js, zs, os_, orb_of, reps, B = enumerar(A, Jmax)
    m = len(reps)
    # agrupar por j
    orden = np.argsort(js, kind="stable")
    js_s, os_s = js[orden], os_[orden]
    uniq, start = np.unique(js_s, return_index=True)
    start = list(start) + [len(js_s)]
    ones = np.ones(m, dtype=np.int64)
    basis = []          # (pivote, vector normalizado)
    rk = 0
    hist = []
    Jlleno = None
    for idx, j in enumerate(uniq):
        if parar_en_lleno and rk == m:
            Jlleno = int(j) - 1 if False else int(uniq[idx - 1])
            break
        v = np.zeros(m, dtype=np.int64)
        bloq = os_s[start[idx]:start[idx + 1]]
        np.add.at(v, bloq, 1)
        v %= P
        for (p, b) in basis:
            f = int(v[p])
            if f:
                v -= f * b
                v %= P
        nz = np.nonzero(v)[0]
        if len(nz):
            p = int(nz[0])
            v = (v * pow(int(v[p]), P - 2, P)) % P
            basis.append((p, v))
            basis.sort(key=lambda t: t[0])
            rk += 1
        hist.append((int(j), rk))
        if rk == m and Jlleno is None:
            Jlleno = int(j)
    return hist, Jlleno, m, B, (js, zs, os_, orb_of, reps)


def en_span_1(A, Jmax):
    """min J con 1 en span{a_j : j <= J}; None si no ocurre hasta Jmax."""
    hist, _, m, B, _ = rango_por_J(A, Jmax)
    js, zs, os_, orb_of, reps, B = enumerar(A, Jmax)
    orden = np.argsort(js, kind="stable")
    js_s, os_s = js[orden], os_[orden]
    uniq, start = np.unique(js_s, return_index=True)
    start = list(start) + [len(js_s)]
    ones = np.ones(m, dtype=np.int64)
    basis = []
    JQ = None
    for idx, j in enumerate(uniq):
        v = np.zeros(m, dtype=np.int64)
        np.add.at(v, os_s[start[idx]:start[idx + 1]], 1)
        v %= P
        for (p, b) in basis:
            f = int(v[p])
            if f:
                v -= f * b
                v %= P
        nz = np.nonzero(v)[0]
        if len(nz):
            p = int(nz[0])
            v = (v * pow(int(v[p]), P - 2, P)) % P
            basis.append((p, v))
            basis.sort(key=lambda t: t[0])
        e = ones.copy()
        for (p2, b2) in basis:
            f = int(e[p2])
            if f:
                e -= f * b2
                e %= P
        if not e.any():
            JQ = int(j)
            break
    return JQ


def dependencias(A, J, m):
    """base del nucleo de la matriz (orbitas)x(shells<=J) sobre Q (mod P)."""
    js, zs, os_, orb_of, reps, B = enumerar(A, J)
    sel = np.nonzero(js <= J)[0]
    jv = js[sel]
    ov = os_[sel]
    columnas = sorted(set(int(x) for x in jv))
    M = np.zeros((m, len(columnas)), dtype=np.int64)
    cidx = {c: i for i, c in enumerate(columnas)}
    for jj, oo in zip(jv, ov):
        M[int(oo), cidx[int(jj)]] += 1
    M %= P
    # RREF por filas (las operaciones de fila preservan el nucleo de M)
    ncol = len(columnas)
    R = M.copy()
    pivotes = []
    row = 0
    for c in range(ncol):
        pr = None
        for r in range(row, m):
            if R[r, c] % P:
                pr = r
                break
        if pr is None:
            continue
        if pr != row:
            R[[row, pr]] = R[[pr, row]]
        inv = pow(int(R[row, c]), P - 2, P)
        R[row] = (R[row] * inv) % P
        for r in range(m):
            if r != row and R[r, c]:
                f = int(R[r, c])
                R[r] = (R[r] - f * R[row]) % P
        pivotes.append((row, c))
        row += 1
        if row == m:
            break
    rk = row
    libres = [c for c in range(ncol) if c not in {c for (_, c) in pivotes}]
    nucleo = []
    for f in libres:
        w = np.zeros(ncol, dtype=np.int64)
        w[f] = 1
        for (r, c) in pivotes:
            w[c] = (-int(R[r, f])) % P
        nucleo.append(w)
    return columnas, rk, nucleo


def main():
    if MODO == "perfil":
        A = int(sys.argv[2])
        Jmax = int(sys.argv[3]) if len(sys.argv) > 3 else None
        M, m, B, _ = mins_orbita(A, 200000 if Jmax is None else Jmax)
        if Jmax is None:
            Jmax = int(M.max()) + 5
        Jmax = max(Jmax, int(M.max()) + 5)
        M, m, B, _ = mins_orbita(A, Jmax)
        N2p = N2_prefijo(Jmax)
        hist, Jlleno, m, B, _ = rango_por_J(A, Jmax, parar_en_lleno=True)
        say("A=%d  B=%d  m=(B+3)/4=%d  Jmax=%d" % (A, B, m, Jmax))
        say("%6s %7s %7s %7s %8s %5s" %
            ("J", "rango", "N2(J)", "n_J", "min", "cg?"))
        Mf = M[:]
        fallos = 0
        for (j, rk) in hist:
            nJ = int((Mf <= j).sum())
            pred = min(N2p[j], nJ)
            cg = "ok" if rk == pred else "NO"
            if cg == "NO":
                fallos += 1
            if j in (0, 1, 2, 3, 4, 5) or cg == "NO" or j % 50 == 0 or j == hist[-1][0]:
                say("%6d %7d %7d %7d %8d %5s" % (j, rk, N2p[j], nJ, pred, cg))
        say("J_sat (rango=m): %s ; m=%d ; J* = min{J: N2>=m} = %s"
            % (Jlleno, m, next((j for j in range(Jmax + 1) if N2p[j] >= m), None)))
        say("fallos de (C_gen) rango = min(N2, n_J) en J<=%d : %d de %d"
            % (hist[-1][0], fallos, len(hist)))
        JQ = en_span_1(A, Jmax)
        say("J_Q = %s ; M(A) = %d" % (JQ, int(M.max())))
        if fallos:
            Jdep = next(j for (j, rk) in hist
                        if rk != min(N2p[j], int((Mf <= j).sum())))
            cols, rk, nucleo = dependencias(A, Jdep, m)
            say("primera dependencia en J=%d: %d columnas, rango %d" % (Jdep, len(cols), rk))
            for w in nucleo[:6]:
                sop = [cols[i] for i in range(len(cols)) if w[i] % P]
                cof = [int(w[i]) if int(w[i]) < P // 2 else int(w[i]) - P
                       for i in range(len(cols)) if w[i] % P]
                say("   relacion: " + " + ".join("%d*a_%d" % (c, s)
                                                 for c, s in zip(cof, sop)))
    elif MODO == "barrido":
        A0, A1 = int(sys.argv[2]), int(sys.argv[3])
        say("A    B     m     M(A)   J_Q    J_sat  J*    n_J*   N2(J*)  (C_gen)")
        for A in range(A0, A1 + 1, 2):
            B = A * A + 1
            m = (B + 3) // 4
            Jmax = int(1.2 * B) + 50
            Mv, mm, Bx, _ = mins_orbita(A, Jmax)
            N2p = N2_prefijo(Jmax)
            Jstar = next((j for j in range(Jmax + 1) if N2p[j] >= m), None)
            hist, Jlleno, m2, B2, _ = rango_por_J(A, Jmax, parar_en_lleno=True)
            nJs = int((Mv <= Jstar).sum()) if Jstar else 0
            # (C_gen) hasta J*
            fallo = 0
            for (j, rk) in hist:
                if j > Jstar:
                    break
                if rk != min(N2p[j], int((Mv <= j).sum())):
                    fallo += 1
            JQ = en_span_1(A, Jstar + 2)
            say("%-4d %-5d %-5d %-6d %-6s %-6s %-5s %-6d %-6d %s"
                % (A, B, m, int(Mv.max()), str(JQ), str(Jlleno), str(Jstar),
                   nJs, N2p[Jstar] if Jstar else -1, "ok" if not fallo else "FALLA(%d)" % fallo))
    elif MODO == "cubierta":
        A0, A1 = int(sys.argv[2]), int(sys.argv[3])
        say("M(A) frente a la cota ceil(B/2 - sqrt(B) + 1/2)")
        say("%4s %8s %8s %8s %8s %s" % ("A", "B", "M(A)", "cota", "B/2", "M==cota?"))
        for A in range(A0, A1 + 1, 2):
            B = A * A + 1
            Jmax = B // 2 + 10
            Mv, m, Bx, _ = mins_orbita(A, Jmax)
            MA = int(Mv.max())
            cota = B / 2 - math.sqrt(B) + 0.5
            say("%-4d %-8d %-8d %-8.3f %-8.2f %s"
                % (A, B, MA, cota, B / 2, "si" if MA == math.ceil(cota) else "no"))
    out.close()


if __name__ == "__main__":
    main()
