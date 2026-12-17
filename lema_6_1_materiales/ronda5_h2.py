# -*- coding: utf-8 -*-
"""Quinta ronda: J_Q(A,h) con columnas esparsas + reduccion por orbitas.

Independiente de niveles2.py: las columnas se construyen por convolucion esparsa
(dict j -> dict code -> conteo), se reducen a una por orbita (A par, accion de U
coordinada a coordinada) y se busca el minimo J con 1 en el span, mod P.

Certificados:
  * SOLUCION: reconstruccion racional y comprobacion EXACTA sobre Z en las m orbitas
    (a_j es U-invariante y 1 tambien: span en orbitas <=> span en clases).
  * DUAL: funcional lambda con lambda.a_j = 0 para j < J y lambda.1 != 0,
    reconstruido y comprobado EXACTO sobre Z  =>  1 no esta en el span (prueba).

Uso:  python ronda5_h2.py h2 A0 A1 [Jmax]      barrido en h=2
      python ronda5_h2.py h1 A [J]
Salida: ronda5_h2_out.txt  (modo h2)   /  ronda5_h1_<A>.txt
"""
import sys
from math import isqrt
from fractions import Fraction
import numpy as np

P = 1000000007
out = None


def say(s):
    print(s, flush=True)
    if out is not None:
        out.write(s + "\n")
        out.flush()


# ----------------------------------------------------------------- 1. columnas
def sparse_cols(A, h, Jmax):
    """dict j -> dict code -> conteo, code en base B (digito 0 = coord 1)."""
    B = A * A + 1
    a1 = {}
    R = isqrt(Jmax)
    for v in range(-R, R + 1):
        vv = v * v
        wmax = isqrt(Jmax - vv)
        for w in range(-wmax, wmax + 1):
            j = vv + w * w
            z = (v + A * w) % B
            d = a1.setdefault(j, {})
            d[z] = d.get(z, 0) + 1
    cur = a1
    for _ in range(2, h + 1):
        nxt = {}
        for j1, d1 in cur.items():
            for j2, d2 in a1.items():
                j = j1 + j2
                if j > Jmax:
                    continue
                tgt = nxt.setdefault(j, {})
                for z1, c1 in d1.items():
                    base = z1 * B
                    for z2, c2 in d2.items():
                        code = base + z2
                        tgt[code] = tgt.get(code, 0) + c1 * c2
        cur = nxt
    return cur


def orbit_map(A, h):
    B = A * A + 1
    N = B ** h
    codes = np.arange(N, dtype=np.int64)
    digs = np.empty((N, h), dtype=np.int64)
    r = codes.copy()
    for i in range(h - 1, -1, -1):
        digs[:, i] = r % B
        r //= B
    imgs = []
    for mul, neg in ((1, False), (A, False), (1, True), (A, True)):
        d = digs * mul % B
        if neg:
            d = (-d) % B
        code = np.zeros(N, dtype=np.int64)
        for i in range(h):
            code = code * B + d[:, i]
        imgs.append(code)
    canon = np.minimum.reduce(imgs)
    reps, orb = np.unique(canon, return_inverse=True)
    return reps, orb, len(reps), N


def dense_cols(A, h, Jmax, reps, orb, m):
    """Una coordenada por orbita, con el valor a_j EN EL REPRESENTANTE de la orbita
    (conteo por clase, no suma sobre la orbita)."""
    sc = sparse_cols(A, h, Jmax)
    N = len(orb)
    rep_de = {}
    for code in range(N):
        o = int(orb[code])
        if o not in rep_de or code < rep_de[o]:
            rep_de[o] = code
    cols = {}
    for j, d in sc.items():
        v = np.zeros(m, dtype=np.int64)
        for o, code in rep_de.items():
            if code in d:
                v[o] = d[code]
        cols[j] = v
    return cols


# ---------------------------------------------------------------- 2. busqueda
def busca(cols, m, p=P):
    ones = np.ones(m, dtype=np.int64)
    basis = []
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
            return j, len(basis)
    return None, len(basis)


# --------------------------------------------------- 3. certificado de solucion
def rac_rec(x, p=P, Bnd=10 ** 6):
    r0, r1, t0, t1 = p, int(x) % p, 0, 1
    while r1 > Bnd:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
    if abs(t1) > Bnd:
        return None
    num, den = r1, t1
    return (-num, -den) if den < 0 else (num, den)


def cert_solucion(cols, m, J, p=P):
    js = [j for j in sorted(cols) if j <= J]
    ncol = len(js)
    M = np.stack([cols[j] for j in js], axis=1)
    R = np.concatenate([M % p, np.ones((m, 1), dtype=np.int64)], axis=1)
    row, piv = 0, []
    for c in range(ncol):
        pr = None
        for r in range(row, m):
            if R[r, c] % p:
                pr = r
                break
        if pr is None:
            continue
        if pr != row:
            R[[row, pr]] = R[[pr, row]]
        R[row] = (R[row] * pow(int(R[row, c]), p - 2, p)) % p
        for r in range(m):
            if r != row and R[r, c]:
                R[r] = (R[r] - int(R[r, c]) * R[row]) % p
        piv.append((row, c))
        row += 1
        if row == m:
            break
    if any(not R[r, :ncol].any() and R[r, ncol] % p for r in range(m)):
        return None
    sol = np.zeros(ncol, dtype=np.int64)
    for (r, c) in piv:
        sol[c] = R[r, ncol]
    fr = [rac_rec(int(sol[i]), p) for i in range(ncol)]
    if any(x is None for x in fr):
        return None
    D = 1
    for (a_, b_) in fr:
        D = D * b_ // __import__("math").gcd(D, b_)
    cD = [fr[i][0] * (D // fr[i][1]) for i in range(ncol)]
    acc = np.zeros(m, dtype=object)
    for i, j in enumerate(js):
        if cD[i]:
            acc = acc + cols[j].astype(object) * int(cD[i])
    if all(int(x) == D for x in acc):
        sop = [(js[i], (fr[i][0], fr[i][1])) for i in range(ncol) if fr[i][0]]
        return D, len(sop), sop
    return None


# ----------------------------------------------------- 4. certificado dual
def cert_dual(cols, m, J, p=P):
    """lambda con lambda.a_j = 0 (j<=J), lambda.1 != 0; exacto sobre Z."""
    js = [j for j in sorted(cols) if j <= J]
    ncol = len(js)
    A = np.stack([cols[j] for j in js], axis=1) % p          # m x ncol
    # sistema  A^T lam = 0 ,  1^T lam = 1   (ncol+1 ecuaciones, m incognitas)
    D = np.concatenate([A.T, np.ones((1, m), dtype=np.int64)], axis=0)  # (ncol+1) x m
    b = np.zeros(ncol + 1, dtype=np.int64)
    b[-1] = 1
    nr = D.shape[0]
    R = np.concatenate([D, b.reshape(-1, 1)], axis=1)
    row = 0
    pivcol = []
    for c in range(m):
        pr = None
        for r in range(row, nr):
            if R[r, c] % p:
                pr = r
                break
        if pr is None:
            continue
        if pr != row:
            R[[row, pr]] = R[[pr, row]]
        R[row] = (R[row] * pow(int(R[row, c]), p - 2, p)) % p
        for r in range(nr):
            if r != row and R[r, c]:
                R[r] = (R[r] - int(R[r, c]) * R[row]) % p
        pivcol.append(c)
        row += 1
        if row == nr:
            break
    if any(not R[r, :m].any() and R[r, m] % p for r in range(nr)):
        return None                      # 1 SI esta en el span mod p
    lam = np.zeros(m, dtype=np.int64)
    for i, c in enumerate(pivcol):
        lam[c] = R[i, m]
    fr = [rac_rec(int(lam[z]), p, 10 ** 8) for z in range(m)]
    if any(x is None for x in fr):
        # permitir solo reconstruir los no nulos
        fr = [(0, 1) if int(lam[z]) == 0 else rac_rec(int(lam[z]), p, 10 ** 8)
              for z in range(m)]
        if any(x is None for x in fr):
            return None
    Dd = 1
    for (a_, b_) in fr:
        Dd = Dd * b_ // __import__("math").gcd(Dd, b_)
    lamZ = np.array([fr[z][0] * (Dd // fr[z][1]) for z in range(m)], dtype=object)
    # comprobacion EXACTA: lamZ . a_j = 0  y  lamZ . 1 != 0
    ok = True
    for i, j in enumerate(js):
        val = 0
        col = cols[j]
        nz = np.nonzero(col)[0]
        for z in nz:
            val += lamZ[z] * int(col[z])
        if val != 0:
            ok = False
            break
    if not ok:
        return None
    total = sum(int(x) for x in lamZ)
    if total == 0:
        return None
    return Dd, total, int((lamZ != 0).sum())


# ---------------------------------------------------------------------- main
def main():
    global out
    modo = sys.argv[1]
    if modo == "h2":
        A0, A1 = int(sys.argv[2]), int(sys.argv[3])
        Jmaxf = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0
        out = open("ronda5_h2_out.txt", "w", encoding="utf-8")
        say("J_Q(A,2) con certificados (solucion exacta + dual exacto)")
        say("%3s %6s %8s %9s %8s %9s %9s %9s %8s %6s" %
            ("A", "B", "m", "J_Q", "J_Q/B", "J/hB", "J/(hB*rt)", "M(A)", "cota hM", "dual"))
        for A in range(A0, A1 + 1, 2):
            B = A * A + 1
            N = B * B
            if N > 70000:
                say("%3d  B^2=%d demasiado grande, omitido" % (A, N))
                continue
            Jmax = int(Jmaxf * B) + 20
            reps, orb, m, N = orbit_map(A, 2)
            cols = dense_cols(A, 2, Jmax, reps, orb, m)
            J, rk = busca(cols, m)
            if J is None:
                say("%3d %6d %8d   J_Q > %d" % (A, B, m, Jmax))
                continue
            cs = cert_solucion(cols, m, J)
            cd = cert_dual(cols, m, J - 1)
            MA = ((A - 1) ** 2 + 1) // 2
            say("%3d %6d %8d %9d %8.3f %8.3f %9.3f %9d %8d %6s" %
                (A, B, m, J, J / B, J / (2.0 * B), J / (2.0 * B * np.sqrt(np.log(2 * B))),
                 MA, 2 * MA,
                 "si" if cd else ("sol=%d" % cs[0] if cs else "-")))
            if cs:
                say("        solucion: D=%d |soporte|=%d" % (cs[0], cs[1]))
            if cd:
                say("        dual: D=%d  lambda.1 != 0  (|supp lambda|=%d)" % (cd[0], cd[2]))
        out.close()
    elif modo == "h1":
        A = int(sys.argv[2])
        J = int(sys.argv[3]) if len(sys.argv) > 3 else None
        out = open("ronda5_h1_%d.txt" % A, "w", encoding="utf-8")
        B = A * A + 1
        Jmax = int(1.4 * B) + 20 if J is None else max(J, 10)
        reps, orb, m, N = orbit_map(A, 1)
        cols = dense_cols(A, 1, Jmax, reps, orb, m)
        Jf, rk = busca(cols, m)
        say("A=%d B=%d m=%d  J_Q=%s (rango final %d)" % (A, B, m, Jf, rk))
        if Jf:
            cs = cert_solucion(cols, m, Jf)
            cd = cert_dual(cols, m, Jf - 1)
            say("  solucion: %s" % ("D=%d |sop|=%d" % (cs[0], cs[1]) if cs else "NO"))
            say("  dual (j<=J-1): %s" % ("D=%d lambda.1=%d |sop|=%d" % (cd[0], cd[1], cd[2])
                                         if cd else "NO"))
        out.close()


if __name__ == "__main__":
    main()
