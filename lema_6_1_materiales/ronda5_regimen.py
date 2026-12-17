# -*- coding: utf-8 -*-
"""Ronda 5: cuantificacion del regimen de Zhang y de los cocientes en h=2."""
import math

print("Regimen de Zhang: a=ceil(sqrt n), d=ceil(sqrt(12n/ceil(log2 n))), g=ceil(a/d),")
print("A_rad=2^ceil(n/(2a)), B=A_rad^2+1, Y=B^g, X=sqrt(n log2 n)")
print("%8s %10s %8s %6s %10s %10s %10s" %
      ("n", "a", "d", "g", "2g+2", "log2 A_rad", "log2 B"))
for k in (16, 32, 64, 128, 256, 512):
    n = 2 ** k
    a = math.ceil(math.sqrt(n))
    d = math.ceil(math.sqrt(12 * n / math.ceil(math.log2(n))))
    g = math.ceil(a / d)
    log2A = math.ceil(n / (2 * a))
    print("%8d %10d %8d %6d %10d %10d %10d" % (n, a, d, g, 2 * g + 2, log2A, 2 * log2A))
print()
print("h=2: cocientes (J_Q de h2_full_out.txt y ronda5_h2_out.txt)")
datos = [(2, 2), (4, 10), (6, 40), (8, 98), (10, 248), (12, 466), (14, 878), (16, 1472)]
print("%3s %6s %8s %7s %8s %8s %9s %10s" %
      ("A", "B", "m2", "J_Q", "J/B", "J/m2", "J/(2B)", "J/(2B*rt)"))
for A, J in datos:
    B = A * A + 1
    m2 = (B * B + 3) // 4
    print("%3d %6d %8d %7d %8.3f %8.4f %8.3f %10.3f" %
          (A, B, m2, J, J / B, J / m2, J / (2 * B),
           J / (2 * B * math.sqrt(math.log(2 * B)))))
print()
print("comparacion con H_h = floor(h(4B)^2/12) en h=2:")
for A, J in datos:
    B = A * A + 1
    H2 = 2 * 16 * B * B // 12
    print("  A=%3d  H_2=%10d  J_Q=%7d  H_2/J_Q=%8.1f" % (A, H2, J, H2 / J))
print()
print("h=1: J_Q/M(A) para A<=40")
JQ1 = {2: 1, 4: 5, 6: 13, 8: 29, 10: 41, 12: 73, 14: 97, 16: 136, 20: 218,
       24: 338, 26: 373, 28: 521, 30: 596, 32: 745, 36: 905, 40: 1201}
for A, J in sorted(JQ1.items()):
    M = ((A - 1) ** 2 + 1) // 2
    print("  A=%3d J_Q=%5d M(A)=%5d  J_Q/M=%.3f" % (A, J, M, J / M))
