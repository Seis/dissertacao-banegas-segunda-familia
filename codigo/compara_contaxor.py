#!/usr/bin/env python3
"""Compara, para os membros genericos, a contagem do Algoritmo 1 (3m-c-3) com o Conta-XOR para graus pequenos
e mede a distribuicao da profundidade. Uso: python3 compara_contaxor.py [m_max]"""
import sys
from collections import Counter
from verifica_forma_fechada import fbc, linhas_reducao, algoritmo1, conta_xor
m_max = int(sys.argv[1]) if len(sys.argv) > 1 else 60
menor = igual = maior = 0; difs = Counter(); faixa = Counter()
for m in range(5, m_max + 1):
    for c in range(1, (m - 1)//3 + 1):
        b = m - 2*c
        especial = 2*b in (3*c,) or b in (2*c, 3*c, 4*c, 5*c)
        if especial: continue
        cx = conta_xor(linhas_reducao(fbc(b, c))); ff = 3*m - c - 3
        reg = 'b<2c' if b < 2*c else ('2c<=b<6c' if b < 6*c else 'b>=6c')
        if cx < ff: menor += 1; faixa[(reg,'CX<')] += 1
        elif cx == ff: igual += 1; faixa[(reg,'=')] += 1
        else: maior += 1; faixa[(reg,'CX>')] += 1
        if b < 2*c: difs[cx - ff == 2*c - b] += 1
print(f"m<= {m_max}: CX<forma fechada: {menor}; iguais: {igual}; CX>forma fechada: {maior}")
print("b<2c com diferenca exata 2c-b:", dict(difs))
for k in sorted(faixa): print(k, faixa[k])
