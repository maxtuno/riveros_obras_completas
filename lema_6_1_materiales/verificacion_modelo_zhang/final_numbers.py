"""Numeros finales reproducibles (con presupuesto de tiempo y log incremental).

Uso:  python -X utf8 final_numbers.py [segundos]
Escribe en final_out.txt linea a linea (flush) para no perder datos si se corta.
"""
import sys, time
from math import ceil, log2
from ecfp import Curve
import algorithm as alg
from test_solver import make_instance

budget = float(sys.argv[1]) if len(sys.argv) > 1 else 60.0
t0 = time.time()
f = open("final_out.txt", "w", encoding="utf-8")


def say(s):
    print(s)
    f.write(s + "\n")
    f.flush()


def run(E, P, Q, r, x, restrict=True, full_J=False, use_imp=False):
    N = E.npoints()
    e2, M = alg.v2(N)
    t = time.time()
    S = alg.SphereSolver(E, P, n_override=(3 + ceil(log2(r)) if use_imp else None),
                         restrict_centers=restrict, full_J_range=full_J)
    r2, st = S.order_by_spheres(M)
    assert r2 == r, (r2, r)
    k0 = S.best_k0(r2)
    q_ord, w_ord = S.nq, S.nw
    S.Q = Q
    S.nq = S.nw = 0
    xr, st2 = S.dlog_by_spheres(r2, M, k0)
    return dict(ok=(xr == x), k0=k0, q_ord=q_ord, q_log=S.nq, w_log=S.nw,
                t=time.time() - t, memo=len(S.net.memo), chain=len(S.A) - 1)


say("== B. Coste de consultas por variante (p=1009, n=13: a=%d B=%d Y=%d J*=%d) =="
    % (alg.params(13)["a"], alg.params(13)["B"], alg.params(13)["Y"],
       alg.params(13)["Jstar"]))
inst = make_instance(1009, seed=7000 + 999, min_order=545)
E, P, Q, r, x = inst
say("  instancia: p=%d #E=%d ord(P)=%d log=%d" % (E.p, E.npoints(), r, x))
prm = alg.params(13)
triples = 0
for k0 in range(1, prm["a"]):
    Bk = prm["B"] ** k0
    ncent = max(0, (8 * prm["a"] * prm["B"] + 1) - 4 * prm["a"] + 1)
    triples += ncent * (prm["Jstar"] + 1)
say("  rango literal del paper (todos los J<=J*, A in [4a,8aB+1]): q_ord = %d (contado)"
    % triples)
for (nombre, kw) in [("centros acotados (0,2M), todos los J<=J*",
                      dict(restrict=True, full_J=True)),
                     ("+ solo J realizables por digitos balanceados",
                      dict(restrict=True, full_J=False)),
                     ("+ n ajustado al bloque impar (n'=3+ceil log2 r)",
                      dict(restrict=True, full_J=False, use_imp=True))]:
    if time.time() - t0 > budget:
        say("  (presupuesto agotado antes de: %s)" % nombre)
        break
    res = run(E, P, Q, r, x, **kw)
    say("  %-52s q_ord=%6d q_log=%6d w_log=%6d memo=%6d ok=%s"
        % (nombre, res["q_ord"], res["q_log"], res["w_log"], res["memo"], res["ok"]))

say("")
say("== F. Umbral del termino de cinta ==")
say("  expresion del paper: max(c/alpha, 6/alpha + alpha/2) con alpha = d log2 n/(2 X_n)")
import math
for c in [8, 10, 12, 13]:
    best = min(((max(c / a, 6 / a + a / 2), a) for a in
                [0.01 * k for k in range(100, 2000)]), key=lambda t: t[0])
    say("   c=%2d -> min = %.6f en alpha=%.4f  (sqrt(12)=%.6f, 2sqrt(2)=%.6f)"
        % (c, best[0], best[1], math.sqrt(12), 2 * math.sqrt(2)))
say("  -> cualquier c <= 12 da el mismo optimo sqrt(12): el termino de cinta es holgado.")
f.close()
