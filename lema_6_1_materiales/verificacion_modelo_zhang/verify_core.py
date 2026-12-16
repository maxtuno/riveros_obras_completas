"""Pruebas basicas de nets.py y ecfp.py (autotest de coherencia)."""
import sys
from ecfp import Curve
from nets import (division_polys, psi_value, net_value_det, NetEvaluator,
                  X_value, C_value, chain_from_M, Omega, Omega_summands, peval, ell_basis)


def test_example_3_3():
    print("== Ejemplo 3.3 del paper: y^2 = x^3 + x + 1 sobre F_13, P=(4,2) ==")
    E = Curve(13, a1=0, a2=0, a3=0, a4=1, a6=1)
    P = (4, 2)
    assert E.is_on(P) and E.is_smooth()
    r = E.order_of(P)
    print("  ord(P) =", r)
    assert r == 9
    # A = 0,1,4,9 -> b = 1,3,5
    A = [0, 1, 4, 9]
    Pp = division_polys(E, 40)
    net = NetEvaluator(E, [P])
    print("  i | sumandos de (3.9) (b=1,3,5) |  Omega | esperado (paper)")
    esperado = {0: (4, 12, 7, 10), 1: (12, 9, 5, 0), 8: (9, 4, 0, 0), 9: (12, 10, 8, 4)}
    ok = True
    for i in [0, 1, 8, 9]:
        v = (i,)
        terms = Omega_summands(net, v, A, Pp)
        om = Omega(net, v, A, Pp)
        esp = esperado[i]
        good = tuple(terms) + (om,) == esp
        ok = ok and good
        print("  %2d | %5d %5d %5d | %6d | %s %s" %
              (i, terms[0], terms[1], terms[2], om, str(esp), "OK" if good else "FALLA"))
    print("  (el paper tabula los sumandos de (3.9), no los C_{b,v})")
    return ok


def test_dets_and_identities():
    print("== (3.2) vs polinomios de division; (3.3) y (3.4) ==")
    casos = [
        (13, dict(a4=1, a6=1), (4, 2)),
        (101, dict(a1=1, a2=3, a3=5, a4=7, a6=11), None),
        (97, dict(a1=0, a2=0, a3=1, a4=2, a6=3), None),
    ]
    ok = True
    for p, coef, pt in casos:
        E = Curve(p, **coef)
        assert E.is_smooth()
        pts = E.points()
        # punto generico con Z != 0 y orden lo mayor posible
        if pt is None:
            cand = max((Q for Q in pts if Q is not None and E.Z(Q) != 0),
                       key=lambda Q: E.order_of(Q))
        else:
            cand = pt
        P = cand
        r = E.order_of(P)
        Pp = division_polys(E, min(r, 12))
        net = NetEvaluator(E, [P])
        for n in range(1, min(r, 12)):
            w = net.W((n,))
            psi = psi_value(Pp, n, P[0], P[1], E)
            if w != psi:
                print("  FALLA (3.2) n=%d: W=%d psi=%d" % (n, w, psi))
                ok = False
        # (3.3): W_{u+v} W_{u-v} = (x(R_v)-x(R_u)) W_u^2 W_v^2
        for u in range(-5, 6):
            for v in range(1, 6):
                lhs = net.W((u + v,)) * net.W((u - v,)) % p
                xu = E.mul(u, P)
                xv = E.mul(v, P)
                if xu is None or xv is None:
                    continue
                rhs = (xv[0] - xu[0]) % p * net.W((u,)) ** 2 % p * net.W((v,)) ** 2 % p
                if lhs != rhs:
                    print("  FALLA (3.3) u=%d v=%d" % (u, v))
                    ok = False
        # (3.4): suma ciclica
        for u in range(-3, 4):
            for v in range(-3, 4):
                for w in range(1, 4):
                    s = 0
                    for (a, b, c) in [(u, v, w), (v, w, u), (w, u, v)]:
                        s = (s + net.W((a + b,)) * net.W((a - b,)) % p * net.W((c,)) ** 2) % p
                    if s != 0:
                        print("  FALLA (3.4) u=%d v=%d w=%d" % (u, v, w))
                        ok = False
    print("  identidades:", "OK" if ok else "FALLA")
    return ok


def test_rank2():
    print("== rango 2: W_{(a,-1)} y (3.3)/(3.4) sobre (P,Q) ==")
    E = Curve(13, a1=0, a2=0, a3=0, a4=1, a6=1)
    P = (4, 2)
    Q = E.mul(3, P)   # Q = 3P
    print("  P =", P, " Q = 3P =", Q)
    assert E.Z(P) != 0 and E.Z(Q) != 0 and P[0] != Q[0]
    net2 = NetEvaluator(E, [P, Q])
    Pp = division_polys(E, 20)
    # W_{(i,-1)} se anula exactamente cuando [i]P = Q, i.e. i = 3 mod 9
    ceros = [i for i in range(0, 30) if net2.W((i, -1)) == 0]
    print("  ceros de W_{(i,-1)} para i in [0,30):", ceros)
    ok = (ceros == [3, 12, 21])
    # (3.3) rango 2
    p = 13
    for u in [(2, -1), (3, 1), (1, 2)]:
        for v in [(1, 1), (2, -1), (0, 1)]:
            uv = tuple(a + b for a, b in zip(u, v))
            umv = tuple(a - b for a, b in zip(u, v))
            lhs = net2.W(uv) * net2.W(umv) % p
            Ru = E.add(E.mul(u[0], P), E.mul(u[1], Q))
            Rv = E.add(E.mul(v[0], P), E.mul(v[1], Q))
            if Ru is None or Rv is None:
                continue
            rhs = (Rv[0] - Ru[0]) % p * net2.W(u) ** 2 % p * net2.W(v) ** 2 % p
            if lhs != rhs:
                print("  FALLA (3.3) rango2 u=%s v=%s" % (u, v))
                ok = False
    print("  rango 2:", "OK" if ok else "FALLA")
    return ok


if __name__ == "__main__":
    a = test_example_3_3()
    b = test_dets_and_identities()
    c = test_rank2()
    print("\nRESUMEN:", "TODO OK" if (a and b and c) else "HAY FALLOS")
    sys.exit(0 if (a and b and c) else 1)
