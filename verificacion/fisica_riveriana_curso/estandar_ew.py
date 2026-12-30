#!/usr/bin/env python3
"""
Fisica de particulas y electrodinamica (ap. H, grupo D).

Todos los numeros de entrada son constantes publicadas (PDG). El script NO
consulta fuentes: los valores estan escritos abajo y se usan como datos
declarados.

(1) Constante de Fermi desde el tiempo de vida del muon:
        Gamma_mu = G_F^2 m_mu^5/(192 pi^3)   (arbol)
        correccion inclusiva QED:  (alpha/2pi)(25/4 - pi^2)
(2) Constante de Fermi como parametro de la EFT de Fermi: una linea de
    matching  G_F/sqrt(2) = g^2/(8 M_W^2).
(3) g desde G_F y M_W;  sin^2 theta_W = 1 - M_W^2/M_Z^2;  e = g sin theta_W;
    1/alpha en el esquema on-shell.
(4) Escala de energia del Higgs:  v = (sqrt(2) G_F)^(-1/2);  m_W = g v/2.
(5) Ancho del W:  Gamma(W-> e nu) = g^2 M_W/(48 pi);  cociente con el ancho
    total.
(6) Acoplamientos de Higgs y de top a partir de masas medidas:
        lambda = m_H^2/(2 v^2),   y_t = sqrt(2) m_t/v.
(7) Corrimiento de alpha con la escala: 1/alpha(M_Z) desde alpha(0).

Uso: python estandar_ew.py
"""
import numpy as np
from math import log, pi, sqrt

# --- datos declarados (PDG) -------------------------------------------------
GF = 1.1663788e-5      # GeV^-2
m_mu = 0.1056583755    # GeV
tau_mu = 2.1969811e-6  # s
hbar_GeV_s = 6.582119569e-25  # GeV s
m_e = 0.51099895000e-3 # GeV
m_tau_lep = 1.77686    # GeV
MW = 80.377            # GeV
MZ = 91.1876           # GeV
mH = 125.25            # GeV
mt = 172.69            # GeV
alpha0 = 1.0 / 137.036
alphas_MZ = 0.1180

def main():
    print("=== (1) tiempo de vida del muon ===")
    Gamma0 = GF**2 * m_mu**5 / (192 * pi**3)
    tau0 = hbar_GeV_s / Gamma0
    print("   Gamma_0 (arbol) = %.6e GeV   ->   tau_0 = %.6e s" % (Gamma0, tau0))
    print("   tau medido      = %.6e s" % tau_mu)
    print("   cociente tau_0/tau_med = %.5f   (discrepancia %.3f %%)"
          % (tau0 / tau_mu, 100 * abs(tau0 / tau_mu - 1)))
    corr = (alpha0 / (2 * pi)) * (25.0 / 4.0 - pi**2)
    tau1 = tau0 / (1 + corr)
    print("   correccion QED 1 loop  (alpha/2pi)(25/4-pi^2) = %+.5f" % corr)
    print("   tau con la correccion  = %.6e s   (discrepancia %.3f %%)"
          % (tau1, 100 * abs(tau1 / tau_mu - 1)))

    print("\n=== (2) G_F como parametro de la EFT de Fermi ===")
    print("   L_eff contiene  -2 sqrt(2) G_F (nu- e)(e nu-) ;")
    print("   matching a un boson W de masa M_W:  G_F/sqrt(2) = g^2/(8 M_W^2).")
    g2 = 8 * MW**2 * GF / sqrt(2)
    g = sqrt(g2)
    print("   g = sqrt(8 M_W^2 G_F/sqrt(2)) = %.6f" % g)

    print("\n=== (3) angulo de Weinberg y alpha on-shell ===")
    s2w = 1.0 - MW**2 / MZ**2
    sw = sqrt(s2w)
    e = g * sw
    alpha_os = e**2 / (4 * pi)
    print("   sin^2 theta_W = 1 - M_W^2/M_Z^2 = %.6f" % s2w)
    print("   sin theta_W = %.6f" % sw)
    print("   e = g sin theta_W = %.6f" % e)
    print("   1/alpha (on-shell) = %.3f" % (1.0 / alpha_os))
    print("   (el valor a q^2=0 es 137.036; el corrimiento es el running)")

    print("\n=== (4) escala de energia del Higgs ===")
    v = (sqrt(2) * GF) ** (-0.5)
    print("   v = (sqrt(2) G_F)^(-1/2) = %.3f GeV" % v)
    print("   m_W = g v / 2 = %.4f GeV  (el valor de entrada M_W: el acuerdo"
          % (g * v / 2))
    print("   es identidad, porque g se definio con G_F y M_W: es la matching)")
    print("   rho = m_W^2/(m_Z^2 cos^2 theta_W) = %.6f   (1 en el arbol)"
          % (MW**2 / (MZ**2 * (1 - s2w))))

    print("\n=== (5) anchos del W y del Z ===")
    GammaW = g**2 * MW / (48 * pi)
    print("   Gamma(W -> e nu) = g^2 M_W/(48 pi) = %.4f GeV" % GammaW)
    print("   con 9 canales (3 leptonicos + 6 quark) ~ 1/9 del total;")
    print("   suma de canales ~ %.2f GeV  (ancho total medido ~ 2.085 GeV)"
          % (9 * GammaW))
    GammaZnu = GF * MZ**3 / (12 * sqrt(2) * pi)
    print("   Gamma(Z -> nu nubar) = G_F M_Z^3/(12 sqrt(2) pi) = %.4f GeV" % GammaZnu)
    Gamma_inv = 0.4990     # GeV, anchura invisible medida en LEP (dato declarado)
    print("   anchura invisible medida = %.4f GeV  ->  N_nu = %.3f"
          % (Gamma_inv, Gamma_inv / GammaZnu))

    print("\n=== (6) acoplamientos de Higgs y de top ===")
    lam = mH**2 / (2 * v**2)
    yt = sqrt(2) * mt / v
    print("   lambda = m_H^2/(2 v^2) = %.5f" % lam)
    print("   y_t = sqrt(2) m_t/v    = %.5f" % yt)
    print("   g-2 del muon a 1 loop: a_mu = alpha/(2 pi) = %.6e" % (alpha0 / (2 * pi)))

    print("\n=== (7) 1/alpha(M_Z): corrimiento con la escala ===")
    # Delta alpha_lept = (alpha/3 pi) [ sum_f ln(M_Z^2/m_f^2) - 5/3 n_f ]
    sumas = 0.0
    for mf in (m_e, m_mu, m_tau_lep):
        sumas += 2 * log(MZ / mf)
    nf = 3
    dalpha_lept = (alpha0 / (3 * pi)) * (sumas - 5.0 / 3.0 * nf)
    print("   Delta alpha (leptones, 1 loop) = %.5f" % dalpha_lept)
    print("   1/alpha(M_Z) solo leptones    = %.2f" % (1.0 / (alpha0 / (1 - dalpha_lept))))
    dahad = 0.0278   # valor declarado: quark livianos (no se calcula aqui)
    print("   Delta alpha (hadronico, declarado) = %.4f" % dahad)
    print("   1/alpha(M_Z) con hadrones     = %.2f"
          % (1.0 / (alpha0 / (1 - dalpha_lept - dahad))))

    print("\n=== (8) constante de estructura fina: dos definiciones ===")
    print("   alpha(0)      = %.6e   1/alpha = %.3f" % (alpha0, 1 / alpha0))
    print("   alpha_os(M_Z) = %.6e   1/alpha = %.2f" % (alpha_os, 1 / alpha_os))
    print("   alpha_s(M_Z)  = %.4f" % alphas_MZ)

if __name__ == "__main__":
    main()
