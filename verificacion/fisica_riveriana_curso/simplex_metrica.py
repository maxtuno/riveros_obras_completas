#!/usr/bin/env python3
"""
Simplex de tres componentes, parametrizacion softmax y metrica inducida (cap. 6).

    theta_1 = e^{q1}/(1 + e^{q1} + e^{q2}),  theta_2 = e^{q2}/(...),  theta_3 = 1/(...)
    G_ab(q) = d_a theta^A  Ghat_AB  d_b theta^B
    caso minimo Ghat = delta :  G_11 = t1 - t1^2, G_12 = -t1 t2, G_22 = t2 - t2^2
    det G = 3 * (t1 t2 t3)^2   [caso Ghat = delta]
    caso Ghat_AB = delta_AB / t_A (metrica de Fisher):
    det G = t1 t2 t3           [identidad verificada en Lean: detG_simplecial]

Se comprueban numericamente:
 (1) suma 1 y positividad;
 (2) el determinante en los dos casos (delta y Fisher) frente a la formula;
 (3) positividad definida por muestreo (autovalores de G).
Uso: python simplex_metrica.py
"""
import numpy as np

def softmax2(q):
    q1, q2 = q
    e1, e2 = np.exp(q1), np.exp(q2)
    d = 1 + e1 + e2
    return np.array([e1 / d, e2 / d, 1 / d])

def jacobian(q, eps=1e-6):
    q = np.asarray(q, float)
    J = np.zeros((3, 2))
    for k in range(2):
        dq = np.zeros(2); dq[k] = eps
        J[:, k] = (softmax2(q + dq) - softmax2(q - dq)) / (2 * eps)
    return J

def G_delta(t):
    t1, t2, t3 = t
    return np.array([[t1 - t1**2, -t1 * t2], [-t1 * t2, t2 - t2**2]])

def G_fisher(t):
    t1, t2, t3 = t
    Ghat = np.diag([1 / t1, 1 / t2, 1 / t3])
    J = jacobian([np.log(t1 / t3), np.log(t2 / t3)])
    return J.T @ Ghat @ J

def main():
    rng = np.random.default_rng(20261229)
    print("%4s %10s %10s %10s %13s %13s %9s"
          % ("q", "t1", "t2", "t3", "detG(delta)", "3(t1t2t3)^2", "err"))
    for q in ([0.0, 0.0], [1.0, -0.5], [-2.0, 2.0], [0.3, 0.7]):
        t = softmax2(q)
        J = jacobian(q)
        Gd = J.T @ J
        det = np.linalg.det(Gd)
        teo = 3 * (t[0] * t[1] * t[2]) ** 2
        print("%4.1f %10.8f %10.8f %10.8f %13.10f %13.10f %9.2e"
              % (q[0], t[0], t[1], t[2], det, teo, abs(det - teo)))

    # determinante en el caso Fisher (identidad del Lema 5.3 generalizada)
    print("\ncaso Ghat_AB = delta_AB / theta_A (Fisher):")
    for q in ([0.0, 0.0], [1.0, -0.5], [-2.0, 2.0]):
        t = softmax2(q)
        Gf = G_fisher(t)
        print("  q=%-12s detG=%.10f prod=%.10f err=%.2e"
              % (str(q).replace(" ", ""), np.linalg.det(Gf),
                 t[0] * t[1] * t[2], abs(np.linalg.det(Gf) - t[0] * t[1] * t[2])))

    # positividad definida por muestreo
    mins = []
    for _ in range(20000):
        q = rng.uniform(-4, 4, size=2)
        t = softmax2(q)
        G = G_delta(t)
        mins.append(np.linalg.eigvalsh(G).min())
    print("\nmuestreo 20000 puntos: min autovalor observado de G(delta) = %.3e" % min(mins))
    print("suma de theta y positividad: peor |sum-1| = %.2e,  min t_i = %.3e"
          % (max(abs(sum(softmax2(rng.uniform(-4, 4, 2))) - 1) for _ in range(1000)),
             min(min(softmax2(rng.uniform(-4, 4, 2))) for _ in range(1000))))

if __name__ == "__main__":
    main()
