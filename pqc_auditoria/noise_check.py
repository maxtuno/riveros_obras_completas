"""Simulacion exacta del ruido de descifrado de Kyber-512 (n=256, k=2, eta1=3,
eta2=2, du=10, dv=4) para contrastar el sigma=79 que cita el articulo 35.

Usa numpy. Semilla fija. Modelo: K-PKE de Kyber r3 con compresion/descompresion
exacta (redondeo entero, como en la implementacion de referencia).
"""
import numpy as np

rng = np.random.default_rng(20261219)
n, k, q = 256, 2, 3329
ETA1, ETA2, DU, DV = 3, 2, 10, 4


def cbd(shape, eta):
    """Binomial centrada: suma de eta bits menos suma de eta bits."""
    b = rng.integers(0, 2, size=shape + (2 * eta,))
    return b[..., :eta].sum(-1).astype(np.int64) - b[..., eta:].sum(-1).astype(np.int64)


def mul(a, b):
    """Producto negaciclico en Z[x]/(x^n+1), sin mod q: r[i] = c[i] - c[i+n]."""
    c = np.convolve(a, b)
    r = c[:n].copy()
    r[:n - 1] -= c[n:2 * n - 1]
    return r


def compress(x, d):
    return (((x.astype(np.int64) << d) + q // 2) // q) % (1 << d)


def decompress(y, d):
    return (((y.astype(np.int64) * q) + (1 << (d - 1))) >> d) % q


N = 4000
ds = []
for _ in range(N):
    A = rng.integers(0, q, size=(k, k, n))
    s = np.array([cbd((n,), ETA1) for _ in range(k)])
    e = np.array([cbd((n,), ETA1) for _ in range(k)])
    r = np.array([cbd((n,), ETA1) for _ in range(k)])
    e1 = np.array([cbd((n,), ETA2) for _ in range(k)])
    e2 = cbd((n,), ETA2)
    msg = rng.integers(0, 2, size=n)

    t = np.array([sum(mul(A[i, j], s[j]) for j in range(k)) + e[i] for i in range(k)]) % q
    u = np.array([sum(mul(A[j, i], r[j]) for j in range(k)) + e1[i] for i in range(k)]) % q
    v = (sum(mul(t[j], r[j]) for j in range(k)) + e2 + msg * ((q + 1) // 2)) % q

    up = decompress(compress(u, DU), DU)
    vp = decompress(compress(v, DV), DV)
    mp = (vp - sum(mul(s[j], up[j]) for j in range(k))) % q
    d = mp - msg * ((q + 1) // 2)
    d = ((d + q // 2) % q) - q // 2
    ds.append(d)

D = np.concatenate(ds).astype(float)
print('muestras:', D.size, '(N=%d ciphertexts x n=%d coefs)' % (N, n))
print('media  = %.3f' % D.mean())
print('sd     = %.3f' % D.std(ddof=1))
print('max|d| = %.1f   (6*sigma = %.1f)' % (abs(D).max(), 6 * D.std(ddof=1)))
print('cuantiles |d|: p99=%.1f  p99.9=%.1f  p99.99=%.1f  max=%.1f' % tuple(
    list(np.quantile(abs(D), [0.99, 0.999, 0.9999])) + [abs(D).max()]))

var_etr = k * n * (ETA1 / 2) * (ETA1 / 2)
var_ste1 = k * n * (ETA1 / 2) * (ETA2 / 2)
var_e2 = ETA2 / 2
print('Var(e^T r)  = %.1f' % var_etr)
print('Var(s^T e1) = %.1f' % var_ste1)
print('Var(e2)     = %.1f' % var_e2)

for d in (DU, DV):
    xs = np.arange(q)
    err = decompress(compress(xs, d), d).astype(float) - xs
    err = ((err + q / 2) % q) - q / 2
    print('redondeo d=%d: var=%.4f  max|e|=%.1f' % (d, err.var(), np.abs(err).max()))
    if d == DV:
        var_v = err.var()
    else:
        var_u = err.var()

var_su = k * n * (ETA1 / 2) * var_u
tot = var_etr + var_ste1 + var_e2 + var_v + var_su
print('Var total (analitica, con redondeos) = %.1f -> sd = %.2f' % (tot, tot ** 0.5))
print('articulo: sigma = 79 para el ruido m\' (p. 474)')
