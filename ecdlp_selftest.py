"""ECDLP: selftest conjunto (modelo + series + interpolacion).

Ejecuta las comprobaciones de ecdlp_model.py, ecdlp_series.py y ecdlp_interp.py en un
solo proceso y escribe ecdlp_selftest_out.txt.  Verificacion exacta (Z/MZ con
M = p y M = p^2, y Fraction); los unicos pasos numericos son los barridos de
constantes, que se contrastan con la forma cerrada.
"""

import ecdlp_model
import ecdlp_series
import ecdlp_interp
import ecdlp_lower

OUT = []


def out(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def main():
    res = []
    res.append(("modelo: minimax", ecdlp_model.check_minmax()))
    res.append(("modelo: valores exactos", ecdlp_model.check_exact_points()))
    res.append(("modelo: barrido (4.1)", ecdlp_model.check_parameters_sweep()))
    res.append(("modelo: d <= a", ecdlp_model.check_d_le_a()))
    res.append(("modelo: transf. X_n/X_b", ecdlp_model.check_xn_xb()))
    res.append(("modelo: formula refinada", ecdlp_model.check_full_formula()))
    res.append(("modelo: parametros", ecdlp_model.check_parameters()))
    ecdlp_model.check_table()
    res.append(("modelo: cruces", ecdlp_model.check_crossovers()))
    res.append(("modelo: suelo", ecdlp_model.check_floor()))
    res.append(("modelo: contabilidad", ecdlp_model.check_accounting()))

    p = 1000003
    ok, _, _ = ecdlp_series.check_system(K=16, a_consts=(5, 7, 11, 13, 17), mod=p,
                                      tag="[cuerpo F_p]")
    res.append(("series: F_p K=16", ok))
    ok, _, _ = ecdlp_series.check_system(K=16, a_consts=(2, 3, 5, 7, 11), mod=p * p,
                                      tag="[anillo local Z/p^2 Z]")
    res.append(("series: Z/p^2 K=16", ok))
    res.append(("series: escalado", ecdlp_series.scaling()))
    res.append(("interpolacion", ecdlp_interp.check_interp()))
    res.append(("cota inferior: cobertura", ecdlp_lower.check_covering()))
    res.append(("cota inferior: Voronoi", ecdlp_lower.check_voronoi()))
    res.append(("cota inferior: suelo", ecdlp_lower.check_minimax_floor()))
    res.append(("cota inferior: A_frec", ecdlp_lower.check_afreq()))
    res.append(("cota inferior: ramas", ecdlp_lower.check_vfloor()))

    out("")
    out("===== RESUMEN ecdlp_selftest =====")
    for k, v in res:
        out("  %-32s %s" % (k, "OK" if v else "FALLA"))
    ok = all(v for _, v in res)
    out("  veredicto global                 %s" % ("OK" if ok else "FALLA"))
    with open("ecdlp_selftest_out.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(OUT) + "\n")
    return ok


if __name__ == "__main__":
    main()
