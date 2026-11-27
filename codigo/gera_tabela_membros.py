#!/usr/bin/env python3
"""Gera a tabela LaTeX dos membros irredutiveis de f_{b,c} com 5 <= m <= M."""
import sys
from math import gcd
from verifica_forma_fechada import fbc, irredutivel, algoritmo1
M = int(sys.argv[1]) if len(sys.argv) > 1 else 40
ex = lambda e: "x" if e == 1 else f"x^{{{e}}}"
for m in range(5, M + 1):
    for c in range(1, (m - 1)//3 + 1):
        b = m - 2*c
        if b > c and irredutivel(fbc(b, c)):
            r, g = algoritmo1(b, c)
            p = max(x[1] for x in r)
            print(f"{m} & ${ex(m)}+{ex(b+c)}+{ex(b)}+{ex(c)}+1$ & {b} & {c} & "
                  f"{gcd(b,c)} & {g} & {p}\\\\")
