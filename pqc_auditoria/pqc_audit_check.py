"""Auditoria PQC: comprobaciones aritmeticas reproducibles (deterministas, sin red).

1. Identidades de parametros de FIPS 203 (ML-KEM) y FIPS 204 (ML-DSA), 2-adicidad.
2. Contraste de las hipotesis de los teoremas formalizados del corpus
   (knowledge/formal-math/lattices) contra los parametros de los estandares.
3. Reproduccion de las estadisticas del CT_Sanity_Check (articulo 35, pp. 473-474):
   momentos exactos, tail exacto de la media por inclusion-exclusion, aproximacion
   gaussiana de la desviacion tipica, Monte Carlo y cota de union.

Ejecutar:  python docs/pqc_auditoria/pqc_audit_check.py
Escribe ademas pqc_audit_out.txt junto al script.
"""
import math
import os
import random
import sys


class _Tee:
    """Duplica stdout en pqc_audit_out.txt (junto al script)."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)

    def flush(self):
        for st in self.streams:
            st.flush()


_here = os.path.dirname(os.path.abspath(__file__))
_out = open(os.path.join(_here, 'pqc_audit_out.txt'), 'w', encoding='utf-8')
sys.stdout = _Tee(sys.__stdout__, _out)


# ---------------- utilidades ----------------

def is_prime(n):
    """Miller-Rabin con bases deterministas para n < 2^64."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def v2(x):
    c = 0
    while x % 2 == 0:
        x //= 2
        c += 1
    return c


def mean_sd(xs):
    m = sum(xs) / len(xs)
    v = sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
    return m, math.sqrt(v)


Q_KEM, Q_DSA, N = 3329, 8380417, 256

# ================================================================
print("== 1. Identidades de parametros ==")
print("q_MLKEM = 3329 = 13*256+1 ?", Q_KEM == 13 * N + 1, "| primo:", is_prime(Q_KEM))
print("q_MLDSA = 8380417 = 32736*256+1 ?", Q_DSA == 32736 * N + 1, "| primo:", is_prime(Q_DSA))
print("q_MLDSA = 2^23-2^13+1 ?", Q_DSA == 2**23 - 2**13 + 1)
print("2n | q-1 (ML-KEM)?", (Q_KEM - 1) % (2 * N) == 0,
      " | 256 | q-1 (ML-DSA)?", (Q_DSA - 1) % 256 == 0)
print("v2(q_MLKEM-1) = %d  -> 2^8 | q-1, 2^9 no | q-1  -> raiz 256 si, 512 no"
      % v2(Q_KEM - 1))
print("v2(q_MLDSA-1) = %d  -> raiz 8192 si" % v2(Q_DSA - 1))

# ================================================================
print()
print("== 2. Hipotesis de los teoremas del corpus vs parametros FIPS ==")
print("-- ModuleLWETheorem (Paper 1, Thm C / 9.1): requiere 11*r*noise^2*n <= q <= 2^n --")
print("   (con noise = eta del estandar, y tambien con noise = 1)")
for name, r, eta in [("ML-KEM-512", 2, 3), ("ML-KEM-768", 3, 2), ("ML-KEM-1024", 4, 2)]:
    lo = 11 * r * eta**2 * N
    lo1 = 11 * r * 1**2 * N
    print("   %-12s ruido=%d: %6d (ratio %6.2f) | noise=1: %6d | q=%d -> %s"
          % (name, eta, lo, lo / Q_KEM, lo1, Q_KEM,
             "FALLA" if lo > Q_KEM else "cumple"))
print("   cota: con q=3329, 11*r*noise^2*n <= q  =>  n <= q/(11 r noise^2) = %.1f, %.1f, %.1f"
      % (Q_KEM / (11 * 2), Q_KEM / (11 * 3), Q_KEM / (11 * 4)))
print("   (r=2,3,4; noise=1): solo hay potencias de dos n <= 128, 64, 64;")

print("-- Estructura Admissible (Thm 9.1), con el parentesis exacto del Lean: --")
print("   largeModulus : 2 * (10*(ln n + 2))^k <= q^(d*m/k),  d=m=r, k=2r --")
for name, r, eta in [("ML-KEM-512", 2, 3), ("ML-KEM-768", 3, 2), ("ML-KEM-1024", 4, 2)]:
    d = m = r
    k = d + m
    lhs = 2 * (10 * (math.log(N) + 2)) ** k
    rhs = Q_KEM ** ((d * m) / k)
    sigma = math.sqrt(eta / 2)          # varianza de la binomial centrada CBD(eta)
    lhs2 = 3 * sigma * math.sqrt(k * N)
    rhs2 = Q_KEM ** ((m) / k)
    print("   %-12s k=%d largeModulus %.3e <= %.3e ? %s | smallNoise %.2f <= %.2f ? %s"
          % (name, k, lhs, rhs, lhs <= rhs, lhs2, rhs2, lhs2 <= rhs2))

print("-- KeyRecoveryInFamiliesTheorem: n >= 2^29 (KEM) / 2^30 (DSA) --")
for name, q, c in [("ML-KEM", Q_KEM, 13), ("ML-DSA", Q_DSA, 32736)]:
    nmax = q // c
    print("   %s: q=%d, q >= %d*n  =>  n <= %d ; con n >= 2^%s el conjunto es VACIO"
          % (name, q, c, nmax, 29 if name == "ML-KEM" else 30))
print("   n estandar = 2^8 = %d ; 2^29 = %d ; 2^30 = %d ; cocientes 2^21, 2^22"
      % (N, 2**29, 2**30))

print("-- ModuleSISTheorem (Thm D(a)): requiere rows<columns y normBound<q --")
print("   normBound(n,r,c,q) = c*n*q^(r/c) ; si r >= c entonces normBound >= q")
for name, r, c in [("ML-DSA-44", 4, 4), ("ML-DSA-65", 6, 5), ("ML-DSA-87", 8, 7)]:
    bound = c * N * Q_DSA ** (r / c)
    print("   %-10s r=%d c=%d  normBound=%.3e  q=%.1e  r<c:%s  normBound<q:%s"
          % (name, r, c, bound, Q_DSA, r < c, bound < Q_DSA))

print("-- Exponente del tiempo 2^(c*r^8*log2^2 n) con n=256 (log2 n = 8) --")
for name, r in [("ML-KEM-512", 2), ("ML-KEM-768", 3), ("ML-KEM-1024", 4),
                ("ML-DSA-44", 4), ("ML-DSA-65", 5), ("ML-DSA-87", 7)]:
    print("   %-12s r=%d  r^8*log2^2 n = %12d" % (name, r, r**8 * 64))

# ================================================================
print()
print("== 3. CT_Sanity_Check (articulo 35, pp. 473-474) ==")

mu = (Q_KEM - 1) / 2
var = (Q_KEM**2 - 1) / 12
sd = var ** 0.5
m4 = sum((x - mu) ** 4 for x in range(Q_KEM)) / Q_KEM
kurt = m4 / var**2
print("uniforme en [0,q): mu=%.2f  sd=%.2f  curtosis=%.4f" % (mu, sd, kurt))
sd_mean = sd / math.sqrt(N)
vs2 = (m4 - var * var * (N - 3) / (N - 1)) / N
sd_of_sd = vs2 ** 0.5 / (2 * sd)
print("sd de la media de 256 coefs = %.4f   (articulo: 60)" % sd_mean)
print("sd de la sd muestral        = %.4f   (articulo: 27)" % sd_of_sd)

# --- tail exacto de la media por inclusion-exclusion ---
total = Q_KEM ** N


def cumulative(t):
    """Numero de vectores en {0..q-1}^n con suma <= t (exacto)."""
    if t < 0:
        return 0
    if t >= N * (Q_KEM - 1):
        return total
    s, j = 0, 0
    while True:
        top = t - j * Q_KEM + N
        if top < N:
            break
        term = math.comb(N, j) * math.comb(top, N)
        s += term if j % 2 == 0 else -term
        j += 1
    return s


lo, hi = 1663 - 360, 1663 + 360          # intervalo del articulo: (1663, 60)
left = cumulative(lo * N - 1)
right = total - cumulative(hi * N)
p_mean = (left + right) / total
print("media fuera de [%d,%d] (exacto, inclusion-exclusion): P = %.4e = 2^%.2f"
      % (lo, hi, p_mean, math.log2(p_mean)))

# --- aproximacion gaussiana para la sd (intervalo (959, 27)) ---
lo_s, hi_s = 959 - 6 * 27, 959 + 6 * 27
from statistics import NormalDist
nd = NormalDist()
p_sd = (1 - nd.cdf((hi_s - sd) / sd_of_sd)) + nd.cdf((lo_s - sd) / sd_of_sd)
print("sd fuera de [%d,%d] (normal): P = %.4e = 2^%.2f" % (lo_s, hi_s, p_sd, math.log2(p_sd)))
print("gaussiana 6 sigma por estadistica: 2*Phi(-6) = %.4e = 2^%.2f"
      % (2 * (1 - nd.cdf(6)), math.log2(2 * (1 - nd.cdf(6)))))
print("cota de union con 4 estadisticas (2*media + 2*sd): %.3e = 2^%.2f"
      % (2 * p_mean + 2 * p_sd, math.log2(2 * p_mean + 2 * p_sd)))
print("cota de union con 4*2*Phi(-6): %.3e = 2^%.2f"
      % (4 * 2 * (1 - nd.cdf(6)), math.log2(4 * 2 * (1 - nd.cdf(6)))))
pc = 6 * p_mean   # Kyber-512: 3 polinomios (u0,u1,v) x 2 estadisticas
print("por ciphertext (Kyber-512, 3 polinomios x 2): P ~ %.2e = 2^%.2f ; "
      "en 2^25 descifrados se esperan %.2f falsos positivos" % (pc, math.log2(pc), pc * 2**25))
print("cota publicada 2^-22 = %.3e ; ratio (publicada/exacta 4 estad.) = %.1f"
      % (2**-22, 2**-22 / (2 * p_mean + 2 * p_sd)))

# --- Monte Carlo: momentos de las estadisticas ---
rng = random.Random(20261219)
NS = 20000
means, sds = [], []
for _ in range(NS):
    xs = [rng.randrange(Q_KEM) for _ in range(N)]
    m = sum(xs) / N
    v = sum((x - m) ** 2 for x in xs) / (N - 1)
    means.append(m)
    sds.append(math.sqrt(v))
mm, ms = mean_sd(means)
sm, ss = mean_sd(sds)
print("Monte Carlo N=%d polinomios de 256 coefs, semilla 20261219:" % NS)
print("  media de medias = %.3f (teo %.3f) ; sd = %.3f (teo %.3f)"
      % (mm, mu, ms, sd_mean))
print("  media de sds    = %.3f (teo %.3f) ; sd = %.3f (teo %.3f)"
      % (sm, sd, ss, sd_of_sd))
