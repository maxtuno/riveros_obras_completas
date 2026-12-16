"""Sieve de sumas de dos cuadrados y umbral de dimension J*(A).

Hecho: a_j(z) = 0 si j no es suma de dos cuadrados (h=1). Por tanto
dim span{a_j : j <= J} <= N2(J) = #{j <= J : j = u^2+v^2}.
Las ecuaciones independientes son m = (B+3)/4  (B = A^2+1, A par).
Luego si 1 in span{...} con J < J*, hay una coincidencia (dim < m).

J*(A) = min{ J : N2(J) >= m }.
Asintotica: N2(J) ~ K0 * J / sqrt(ln J)  (K0 = 0.7642236535... Landau-Ramanujan)
  => J*(A) ~ (A^2/(4 K0)) sqrt(2 ln A),  es decir  J*/B -> sqrt(2 ln A)/(4 K0) -> inf.

Salida: n2_sieve_out.txt
"""
from math import isqrt, log, sqrt

K0 = 0.7642236535892206

out = open("n2_sieve_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def n2_indicator(N):
    """bytearray ok[0..N], ok[n]=1 sii n es suma de dos cuadrados."""
    ok = bytearray(b"\x01") * (N + 1)
    if N >= 1:
        ok[0] = 1
    # criba: para cada primo p=3 mod 4, marcar los multiplos con exponente impar
    sieve = bytearray([1]) * (N + 1)
    sieve[0] = 0
    if N >= 1:
        sieve[1] = 0
    for p in range(2, isqrt(N) + 1):
        if sieve[p]:
            for q in range(p * p, N + 1, p):
                sieve[q] = 0
    tail = bytearray([1]) * (N + 1)
    for p in range(3, N + 1, 4):
        if sieve[p]:                      # p = 3 mod 4 primo
            # marcar exactamente los n con v_p(n) impar: n = p^(2a+1) * m, p no | m
            pk = p
            while pk <= N:
                for q in range(pk, N + 1, pk):
                    if (q // pk) % p != 0:
                        tail[q] = 0
                if pk > N // (p * p):
                    break
                pk *= p * p
    for n in range(N + 1):
        if tail[n] == 0 and ok[n]:
            ok[n] = 0
    return ok


def main():
    N = 2_000_000
    say("criba hasta N=%d" % N)
    ok = n2_indicator(N)
    pref = [0] * (N + 1)
    c = 0
    for n in range(N + 1):
        c += ok[n]
        pref[n] = c
    say("N2(N) = %d   (K0 N/sqrt(ln N) = %.0f, ratio %.4f)"
        % (c, K0 * N / sqrt(log(N)), c / (K0 * N / sqrt(log(N)))))
    say("")
    say("J*(A) = min{J : N2(J) >= (B+3)/4},  B = A^2+1")
    say("%6s %10s %7s %11s %10s %10s %10s" %
        ("A", "B", "m", "J*", "J*/B", "J* pred", "ratio"))
    import bisect
    for A in [10, 20, 40, 60, 80, 100, 120, 160, 180, 200, 300, 400, 600, 800, 1000, 1400]:
        B = A * A + 1
        m = (B + 3) // 4
        if m > pref[N]:
            say("%6d  fuera de rango (m=%d > N2)" % (A, m))
            continue
        # buscar J con pref[J] >= m
        lo, hi = 0, N
        while lo < hi:
            mid = (lo + hi) // 2
            if pref[mid] >= m:
                hi = mid
            else:
                lo = mid + 1
        J = lo
        pred = (A * A / (4 * K0)) * sqrt(2 * log(A))
        say("%6d %10d %7d %11d %10.4f %10.0f %10.4f" %
            (A, B, m, J, J / B, pred, J / pred))
    say("")
    say("Prediccion asintotica: J*/B = sqrt(2 ln A)/(4 K0) = sqrt(2 ln A)/3.057")
    for A in [100, 1000, 10 ** 4, 10 ** 6, 10 ** 10, 10 ** 20, 10 ** 40]:
        say("   A=10^%-4.0f  J*/B pred = %.4f" %
            (log(A, 10), sqrt(2 * log(A)) / (4 * K0)))
    out.close()


if __name__ == "__main__":
    main()
