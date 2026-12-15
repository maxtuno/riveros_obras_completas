#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificador independiente del modelo emitido por hess_sat.py.

No importa hess_sat: parsea el CNF y la linea 'v ...' por su cuenta.
Uso: python verify_model.py test.cnf run_out.txt
"""
import sys


def main() -> int:
    cnf_path, out_path = sys.argv[1], sys.argv[2]
    text = open(cnf_path, encoding="utf-8-sig").read()
    clauses = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith(("c", "p", "%")):
            continue
        lits = tuple(int(t) for t in s.split())
        assert lits[-1] == 0, f"clausula sin terminador: {s!r}"
        clauses.append(lits[:-1])
    model = None
    raw = open(out_path, "rb").read()
    content = None
    for enc in ("utf-8", "utf-16"):
        try:
            content = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if content is None:
        raise SystemExit("no se pudo decodificar la salida")
    for line in content.splitlines():
        if line.startswith("v "):
            model = [int(t) for t in line.split()[1:-1]]
            break
    assert model is not None, "no se encontro la linea 'v ...'"
    bits = [1 if v > 0 else 0 for v in model]
    n = max(abs(v) for cl in clauses for v in cl)
    assert len(bits) == n, f"modelo de {len(bits)} vars, CNF con n={n}"
    ok = all(
        any((lit > 0 and bits[abs(lit) - 1]) or (lit < 0 and not bits[abs(lit) - 1])
            for lit in cl)
        for cl in clauses
    )
    print(f"clausulas={len(clauses)} n={n} SAT_independiente={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())