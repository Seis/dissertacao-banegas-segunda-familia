#!/usr/bin/env python3
"""
Verificacao simbolica da forma fechada da reducao modulo
f_{b,c}(x) = x^{b+2c} + x^{b+c} + x^b + x^c + 1  (segunda familia de Banegas).

Cada valor do circuito e representado por uma mascara de bits sobre as
entradas d_0, ..., d_{2m-2}: o bit j vale 1 se d_j entra no XOR.
Assim, uma porta XOR e um XOR de inteiros, e a correcao do programa e
verificada comparando cada saida com a linha correspondente da matriz
de reducao.

Uso:  python3 verifica_forma_fechada.py [m_max]
"""
import sys, random
from math import gcd

# ---------------------------------------------------------------- polinomios
def pmod(a, f):
    df = f.bit_length() - 1
    while a and a.bit_length() - 1 >= df:
        a ^= f << (a.bit_length() - 1 - df)
    return a

def pmulmod(a, b, f):
    r = 0
    while b:
        if b & 1: r ^= a
        b >>= 1; a <<= 1
        if a >> (f.bit_length() - 1) & 1: a ^= f
    return pmod(r, f)

def pgcd(a, b):
    while b: a, b = b, pmod(a, b)
    return a

def primos(n):
    p, d, out = n, 2, []
    while d * d <= p:
        if p % d == 0:
            out.append(d)
            while p % d == 0: p //= d
        d += 1
    if p > 1: out.append(p)
    return out

def irredutivel(f):
    """Teste de Rabin sobre F_2."""
    m = f.bit_length() - 1
    def x2k(k):
        y = 2
        for _ in range(k): y = pmulmod(y, y, f)
        return y
    if x2k(m) != pmod(2, f): return False
    for p in primos(m):
        if pgcd(f, x2k(m // p) ^ 2) != 1: return False
    return True

def fbc(b, c):
    return (1 << (b + 2*c)) | (1 << (b + c)) | (1 << b) | (1 << c) | 1

# ------------------------------------------------------- matriz de reducao
def linhas_reducao(f):
    """Para cada saida r_i, a mascara das entradas d_j com x^j mod f contendo x^i."""
    m = f.bit_length() - 1
    rows = [0] * m
    for j in range(2*m - 1):
        col = pmod(1 << j, f)
        for i in range(m):
            if col >> i & 1: rows[i] |= 1 << j
    return rows

def contagem_direta(rows):
    return sum(bin(r).count("1") - 1 for r in rows)

# --------------------------------------------------- Algoritmo 1 (simbolico)
class Programa:
    def __init__(self): self.portas = 0
    def xor(self, a, b):
        self.portas += 1
        return (a[0] ^ b[0], max(a[1], b[1]) + 1)   # (mascara, profundidade)

def algoritmo1(b, c, baixa_profundidade=False):
    m = b + 2*c; n = m - 2
    P = Programa()
    d = [(1 << i, 0) for i in range(2*m - 1)]
    h = [d[m + s] for s in range(n + 1)]
    # camada 1: somas-pente
    if not baixa_profundidade:
        C = [None] * (n + 1)
        for t in range(n, -1, -1):
            C[t] = P.xor(h[t], C[t + 3*c]) if t + 3*c <= n else h[t]
    else:
        C = list(h); passo = 3*c
        while passo <= n:
            C = [P.xor(C[t], C[t + passo]) if t + passo <= n else C[t]
                 for t in range(n + 1)]
            passo *= 2
    Cz = lambda t: C[t] if t <= n else (0, 0)
    # camada 2: pares compartilhados
    Z = [P.xor(C[i], h[i + b + c]) for i in range(c - 1)]
    # camada 3: valores U_k
    U = []
    for k in range(m):
        if k <= c - 2:           U.append(P.xor(Z[k], Cz(k + c)))
        elif k == c - 1:         U.append(P.xor(C[c - 1], Cz(2*c - 1)))
        elif k <= 2*c - 2:       U.append(P.xor(Z[k - c], Cz(k + c)))
        elif k <= b + c - 2:     U.append(P.xor(C[k - c], Cz(k + c)))
        else:                    U.append(C[k - c])
    # camada 4: saidas
    r = []
    for i in range(m):
        t = P.xor(d[i], U[i])
        r.append(P.xor(t, U[i - b]) if i >= b else t)
    return r, P.portas

def profundidade_teorica(b, c):
    return (b + 2*c - 2) // (3*c) + 4

# --------------------------------------- quociente: forma fechada x divisao
def quociente_simbolico(b, c):
    """Resolve h_j = q_j + q_{j+c} + q_{j+2c} + q_{j+b+c} de cima para baixo."""
    m = b + 2*c; n = m - 2
    q = [0] * (n + 1)
    get = lambda k: q[k] if k <= n else 0
    for j in range(n, -1, -1):
        q[j] = (1 << j) ^ get(j + c) ^ get(j + 2*c) ^ get(j + b + c)
    return q            # mascaras sobre h_0..h_n

def quociente_fechado(b, c):
    m = b + 2*c; n = m - 2
    Cm = [0] * (n + 1)
    for t in range(n, -1, -1):
        Cm[t] = (1 << t) ^ (Cm[t + 3*c] if t + 3*c <= n else 0)
    g = lambda v, k: v[k] if k <= n else 0
    hh = lambda k: (1 << k) if k <= n else 0
    return [g(Cm, j) ^ g(Cm, j + c) ^ hh(j + b + c) for j in range(n + 1)]

# ------------------------------------------------ formulacao em palavras
def reducao_palavras(D, b, c):
    m = b + 2*c; n = m - 2
    L = D & ((1 << m) - 1); H = D >> m
    C = H; passo = 3*c
    while passo <= n:
        C ^= C >> passo; passo *= 2
    Q = C ^ (C >> c) ^ (H >> (b + c))
    U = Q ^ (Q << c)
    return (L ^ U ^ (U << b)) & ((1 << m) - 1)

# ------------------------------------------------- Conta-XOR (guloso)
def conta_xor(rows):
    linhas = [set(i for i in range(r.bit_length()) if r >> i & 1) for r in rows]
    prox = max(r.bit_length() for r in rows); novas = 0
    while True:
        freq = {}
        for L in linhas:
            s = sorted(L)
            for a in range(len(s)):
                for bb in range(a + 1, len(s)):
                    p = (s[a], s[bb]); freq[p] = freq.get(p, 0) + 1
        if not freq: break
        melhor = max(freq.values())
        if melhor < 2: break
        par = min(p for p, v in freq.items() if v == melhor)
        for L in linhas:
            if par[0] in L and par[1] in L:
                L.discard(par[0]); L.discard(par[1]); L.add(prox)
        prox += 1; novas += 1
    return novas + sum(len(L) - 1 for L in linhas)

# ------------------------------------------------------------------ main
def verifica(m_max):
    total = 0; prof_igual = 0
    for m in range(5, m_max + 1):
        for c in range(1, (m - 1)//3 + 1):
            b = m - 2*c
            if b <= c: continue
            rows = linhas_reducao(fbc(b, c))
            r, g = algoritmo1(b, c)
            assert [x[0] for x in r] == rows, (b, c)
            assert g == 3*m - c - 3, (b, c, g)
            prof = max(x[1] for x in r)
            assert prof <= profundidade_teorica(b, c)
            prof_igual += prof == profundidade_teorica(b, c) - 1
            assert quociente_simbolico(b, c) == quociente_fechado(b, c)
            rl, gl = algoritmo1(b, c, baixa_profundidade=True)
            assert [x[0] for x in rl] == rows
            n = m - 2; sdup = 0
            while 3*c*(1 << sdup) <= n: sdup += 1
            extra = sum(max(0, n + 1 - 3*c*(1 << j)) for j in range(1, sdup))
            assert gl == 3*m - c - 3 + extra, (b, c, gl)
            assert max(x[1] for x in rl) <= sdup + 4
            for _ in range(20):
                D = random.getrandbits(2*m - 1)
                assert reducao_palavras(D, b, c) == pmod(D, fbc(b, c))
            total += 1
    return total, prof_igual

if __name__ == "__main__":
    m_max = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    tot, pi = verifica(m_max)
    print(f"membros verificados (5 <= m <= {m_max}): {tot}; "
          f"profundidade = floor(n/3c)+3 em {pi} ({100*pi/tot:.1f}%)")
    print("\nGrau 19:")
    for c in range(1, 7):
        b = 19 - 2*c
        if b > c: print(f"  f_{{{b},{c}}} irredutivel? {irredutivel(fbc(b,c))}")
    b, c = 13, 3; f = fbc(b, c); rows = linhas_reducao(f)
    r, g = algoritmo1(b, c)
    print(f"  f_13,3: dXOR={contagem_direta(rows)} alg1={g} prof={max(x[1] for x in r)} "
          f"CX={conta_xor(rows)}")
    p = (1<<19)|(1<<5)|(1<<2)|2|1
    rp = linhas_reducao(p)
    print(f"  p=x^19+x^5+x^2+x+1: irred={irredutivel(p)} dXOR={contagem_direta(rp)} CX={conta_xor(rp)}")
    A, B = 0x44885, 0x29532
    D = 0
    for i in range(19):
        if A >> i & 1: D ^= B << i
    print(f"  D=0x{D:010X}  R=0x{pmod(D,f):05X}  palavras=0x{reducao_palavras(D,b,c):05X}")
    print("\nGrau 16: f_6,5:", end=" ")
    rows = linhas_reducao(fbc(6,5)); r,g = algoritmo1(6,5)
    print(f"irred={irredutivel(fbc(6,5))} dXOR={contagem_direta(rows)} alg1={g} CX={conta_xor(rows)}")
    print("\nGraus NIST:")
    for (b, c) in [(71,46),(83,75),(201,16),(179,115),(265,72),(207,182),(359,106),(527,22)]:
        m = b + 2*c; f = fbc(b, c); rows = linhas_reducao(f)
        r, g = algoritmo1(b, c); rl, gl = algoritmo1(b, c, True)
        print(f"  m={m} b={b} c={c} irred={irredutivel(f)} dXOR={contagem_direta(rows)} "
              f"alg1={g} prof={max(x[1] for x in r)} baixa_prof: portas={gl} prof={max(x[1] for x in rl)}")
