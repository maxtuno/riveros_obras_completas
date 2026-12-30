#!/usr/bin/env python3
"""
Informacion de Fisher eficiente y verosimilitud perfilada (cap. 10, ap. C).

Identidad central:
    I_eff = I_tt - I_tn I_nn^{-1} I_nt        (complemento de Schur)

Ejemplo gaussiano resoluble:  y_1..y_n ~ N(theta, eta), parametros (theta, eta).
    ell = -(n/2) log(2 pi eta) - (1/(2 eta)) sum (y_i - theta)^2
    I_tt = n/eta,  I_tn = 0,  I_nn = n/(2 eta^2)
    I_eff = n/eta
Perfil: eta_hat(theta) = (1/n) sum (y_i - theta)^2 ;
    ell_prof(theta) = -(n/2) log( 2 pi eta_hat(theta) ) - n/2
    -d^2 ell_prof / d theta^2 |_{theta0}  ->  n/eta0   (identidad exacta de
    segundo orden mas fluctuacion O(n^{-1/2}) de la muestra).

Se verifican tres cosas:
 (1) Schur = bloque de Fisher exacto (nivel algebraico, doble precision);
 (2) la curvatura de la log-verosimilitud perfilada coincide con I_eff
     hasta fluctuacion muestral O(n^{-1/2});
 (3) -2 log L perfilada ~ chi^2_1 (Wilks) por muestreo Monte Carlo.
Uso: python schur_fisher.py
"""
import numpy as np

def fisher(theta, eta, n):
    I = np.zeros((2, 2))
    I[0, 0] = n / eta
    I[0, 1] = 0.0
    I[1, 0] = 0.0
    I[1, 1] = n / (2 * eta**2)
    return I

def schur(I):
    I_tt, I_tn, I_nn = I[0, 0], I[0, 1], I[1, 1]
    return I_tt - I_tn * I_nn**-1 * I_tn

def loglik(y, theta, eta):
    n = len(y)
    return -0.5 * n * np.log(2 * np.pi * eta) - np.sum((y - theta) ** 2) / (2 * eta)

def ell_prof(y, theta):
    n = len(y)
    eta_hat = np.sum((y - theta) ** 2) / n
    return -0.5 * n * np.log(2 * np.pi * eta_hat) - n / 2

def main():
    n, theta0, eta0 = 50000, 0.0, 1.0
    rng = np.random.default_rng(20261229)
    y = rng.normal(theta0, np.sqrt(eta0), n)

    I = fisher(theta0, eta0, n)
    print("n =", n, " theta0 =", theta0, " eta0 =", eta0)
    print("I =", I.tolist())
    print("I_eff (Schur) =", schur(I), "   n/eta0 =", n / eta0)

    # curvatura numerica de la log-verosimilitud perfilada en theta0
    h = 1e-4
    d2 = (ell_prof(y, theta0 + h) - 2 * ell_prof(y, theta0) + ell_prof(y, theta0 - h)) / h**2
    curv = -d2
    print("-d^2 ell_prof/dtheta^2 = %.4f" % curv)
    print("   (I_eff = %.4f, err.rel = %.2e)"
          % (schur(I), abs(curv - schur(I)) / schur(I)))

    # promedio Monte Carlo de la curvatura: converge a I_eff
    reps = 200
    vals = []
    for r in range(reps):
        yy = rng.normal(theta0, np.sqrt(eta0), n)
        d2 = (ell_prof(yy, theta0 + h) - 2 * ell_prof(yy, theta0) + ell_prof(yy, theta0 - h)) / h**2
        vals.append(-d2)
    print("media MonteCarlo de la curvatura (%d muestras) = %.3f  +- %.3f"
          % (reps, np.mean(vals), np.std(vals) / np.sqrt(reps)))

    # Wilks: -2 (ell_prof(theta0) - ell_prof(theta_max)) ~ chi^2_1
    w = []
    for r in range(2000):
        yy = rng.normal(theta0, np.sqrt(eta0), n)
        yb = np.mean(yy)
        w.append(2 * (ell_prof(yy, yb) - ell_prof(yy, theta0)))
    w = np.array(w)
    print("Wilks: media = %.4f (teor 1),  var = %.4f (teor 2)"
          % (w.mean(), w.var()))
    print("       cuantil 95%% = %.4f (teor 3.841)" % np.quantile(w, 0.95))

if __name__ == "__main__":
    main()
