"""Prueba del solver de esferas contra fuerza bruta.

Uso:  python -X utf8 test_solver.py [p_max] [semilla]
"""
import sys, time, random
from math import ceil, log2
from ecfp import Curve
import algorithm as alg


def make_instance(p, seed=0, want_odd=True, min_order=None):
    rng = random.Random(seed)
    for _ in range(200):
        E = Curve(p, a1=rng.randrange(p), a2=rng.randrange(p), a3=rng.randrange(p),
                  a4=rng.randrange(p), a6=rng.randrange(p))
        if not E.is_smooth():
            continue
        pts = E.points()
        cands = [R for R in pts if R is not None and E.Z(R) != 0]
        if not cands:
            continue
        P = rng.choice(cands)
        r = E.order_of(P)
        if want_odd and r % 2 == 0:
            continue
        if min_order and r < min_order:
            continue
        x = rng.randrange(r)
        Q = E.mul(x, P)
        return E, P, Q, r, x
    return None


def main():
    p_max = int(sys.argv[1]) if len(sys.argv) > 1 else 1009
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    n = 3 + ceil(log2(p_max))
    P_ = alg.params(n)
    lim = 8 * P_["a"] * P_["B"]
    print("p=%d  n=%d  parametros: a=%d d=%d g=%d B=%d Y=%d J*=%d  8aB=%d"
          % (p_max, n, P_["a"], P_["d"], P_["g"], P_["B"], P_["Y"], P_["Jstar"], lim))
    inst = make_instance(p_max, seed=seed, min_order=lim + 1)
    if inst is None:
        print("no se encontro instancia con ord > 8aB")
        return
    E, P, Q, r, x = inst
    print("curva a=(%d,%d,%d,%d,%d) #E=%d  ord(P)=%d  log x=%d"
          % (E.a1, E.a2, E.a3, E.a4, E.a6, E.npoints(), r, x))
    N = E.npoints()
    e2, M = alg.v2(N)
    print("N = 2^%d * %d  (M = %d anula P: %s)" % (e2, M, M, E.mul(M, P) is None))
    t0 = time.time()
    S = alg.SphereSolver(E, P, verbose=True)
    r2, st = S.order_by_spheres(M)
    t1 = time.time()
    print("orden por esferas: r=%d (esperado %d)  via=%s  queries=%d  Omega=%d  %.2fs"
          % (r2, r, st["path"], st["queries"], S.nw, t1 - t0))
    assert r2 == r
    k0 = S.best_k0(r2)
    print("k0 =", k0)
    S.Q = Q
    S._wcache.clear()
    S.nq = 0
    S.nw = 0
    t0 = time.time()
    xr, st2 = S.dlog_by_spheres(r2, M, k0)
    t1 = time.time()
    print("dlog por esferas: x=%s (esperado %d)  queries=%d  Omega=%d  %.2fs"
          % (xr, x, st2["queries"], S.nw, t1 - t0))
    assert xr == x


if __name__ == "__main__":
    main()
