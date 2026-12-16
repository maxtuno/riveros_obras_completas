"""Prueba rapida y acotada en tiempo de solve_fast(): escribe resultados incrementalmente.

Uso:  python -X utf8 bench_small.py <segundos_presupuesto>
"""
import sys, time, random
from math import ceil, log2
from ecfp import Curve
import algorithm as alg

budget = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0
t0 = time.time()
out = open("out5.txt", "w", encoding="utf-8")
ok = bad = 0
print("presupuesto: %.1fs" % budget)
for p in [101, 251, 503, 1009]:
    for s in range(40):
        if time.time() - t0 > budget:
            break
        rng = random.Random(9000 + 100 * p + s)
        E = Curve(p, a1=rng.randrange(p), a2=rng.randrange(p),
                  a3=rng.randrange(p), a4=rng.randrange(p), a6=rng.randrange(p))
        if not E.is_smooth():
            continue
        pts = E.points()
        cands = [R for R in pts if R is not None and E.Z(R) != 0]
        if not cands:
            continue
        P = rng.choice(cands)
        r = E.order_of(P)
        x = rng.randrange(r)
        Q = E.mul(x, P)
        xs, _ = alg.solve_fast(E, P, Q)
        line = "p=%4d r=%5d x=%5d -> %5s %s" % (p, r, x, xs, "OK" if xs == x else "FALLO")
        print(line)
        out.write(line + "\n")
        out.flush()
        if xs == x:
            ok += 1
        else:
            bad += 1
    if time.time() - t0 > budget:
        break
line = "RESUMEN solve_fast: %d OK, %d fallos, %.1fs" % (ok, bad, time.time() - t0)
print(line); out.write(line + "\n"); out.close()
