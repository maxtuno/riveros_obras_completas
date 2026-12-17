# -*- coding: utf-8 -*-
"""Ronda 5c: que constante c importa, y suelos de la constante.

Modelo: coste ~ 2^{c * core(b)}, core(b) = sqrt(ln q * ln ln q)/ln 2, q ~ 2^b.
Suelo de la constante: f(alpha)=max(c1/alpha, c2/alpha + gamma*alpha)
  -> min = 2 sqrt(gamma c2)     si c1 <= 2 c2
           c1 sqrt(gamma/(c1-c2)) si c1 >= 2 c2
  con c2 -> 0:  sqrt(c1*gamma).

Salida: ronda5_c_out.txt
"""
import math

out = open("ronda5_c_out.txt", "w", encoding="utf-8")


def say(s):
    print(s, flush=True)
    out.write(s + "\n")
    out.flush()


def core(b):
    lnq = b * math.log(2)
    return math.sqrt(lnq * math.log(lnq)) / math.log(2)


def cota(c1, c2, gamma):
    """min_{alpha>0} max(c1/alpha, c2/alpha + gamma*alpha)."""
    if c1 <= 2 * c2:
        return 2 * math.sqrt(gamma * c2), math.sqrt(c2 / gamma)
    return c1 * math.sqrt(gamma / (c1 - c2)), math.sqrt((c1 - c2) / gamma)


say("core(b) = sqrt(ln q * ln ln q)/ln 2, q ~ 2^b")
for b in (64, 128, 256, 512):
    say("   b=%4d  core=%.4f" % (b, core(b)))

b = 256
K = core(b)
say("")
say("Targets en b=256 bits (sin D_* ni o(1)): c <= target/K")
for t in (128, 100, 90, 80, 64):
    say("   objetivo 2^%-4d  c <= %.4f" % (t, t / K))
say("")
say("Con sobrecoste en bits (D_* = 2^{O(sqrt n)}, o(1)): c <= (target - sobrecoste)/K")
for ov in (20, 30, 40):
    say("   sobrecoste +%d bits: %s" % (ov, ",  ".join(
        "2^%d -> %.3f" % (t, max(0.0, (t - ov) / K)) for t in (128, 90, 80))))
say("")
say("Constante del documento y su coste:")
for c in (10 / math.sqrt(12), math.sqrt(12), 2 * math.sqrt(2), 2.0):
    say("   c=%.4f  ->  log2 ops = %.2f bits" % (c, c * K))

say("")
say("Suelo de la constante (c2 = 0: el Lema 6.1 gratis), gamma = 1/2")
for c1 in (10, 8, 6, 4):
    f, al = cota(c1, 0.0, 0.5)
    say("   c1=%2d -> suelo sqrt(c1/2) = %.4f   (%.1f bits en b=256)"
        % (c1, f, f * K))

say("")
say("Efecto de bajar gamma (exponente de n^{gamma d}) en vez de alpha/2")
say("   %6s %8s %8s %8s" % ("gamma", "c1=10,c2=4", "c1=8,c2=4", "c2=0,c1=8"))
for g in (0.5, 1/3, 0.25, 1/6, 0.125):
    a = cota(10, 4, g)[0]
    bb = cota(8, 4, g)[0]
    cc = cota(8, 0, g)[0]
    say("   %6.4f %11.4f %8.4f %8.4f" % (g, a, bb, cc))

say("")
say("Umbral exacto: c = c1 sqrt(gamma/(c1-c2))  =>  gamma = c^2 (c1-c2)/c1^2")
for obj in (2.0, 1.8, 1.6):
    for c1, c2, lab in ((8, 4, "RAM  c1=8,c2=4"), (10, 4, "cinta c1=10,c2=4")):
        g = obj * obj * (c1 - c2) / (c1 * c1)
        say("   c <= %.1f, %s:  gamma <= %.4f" % (obj, lab, g))
out.close()
