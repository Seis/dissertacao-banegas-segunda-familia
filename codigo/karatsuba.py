#!/usr/bin/env python3
"""
Multiplicacao polinomial sobre F_2: produto escolar e Karatsuba, como
programas simbolicos com contagem de portas AND/XOR e de profundidade.

Cada valor e um par (forma, profundidade XOR). Antes do AND, a forma e
uma mascara linear sobre os bits de a (ou de b); depois do AND, e uma
forma bilinear: uma mascara sobre os pares (i, j), indice i*m + j.
A profundidade conta portas XOR; todo caminho tem exatamente um AND.

Uso: python3 karatsuba.py
"""
from verifica_forma_fechada import fbc, algoritmo1

class Contador:
    def __init__(self): self.xor = 0; self.and_ = 0

def soma(K, u, v):
    if u is None: return v
    if v is None: return u
    K.xor += 1
    return (u[0] ^ v[0], max(u[1], v[1]) + 1)

def soma_arvore(K, termos):
    """Soma em arvore balanceada (profundidade minima)."""
    termos = [t for t in termos if t is not None]
    if not termos: return None
    while len(termos) > 1:
        termos = sorted(termos, key=lambda t: t[1])      # menos profundos primeiro
        u, v = termos[0], termos[1]
        termos = termos[2:] + [soma(K, u, v)]
    return termos[0]

def produto_and(K, la, lb, m):
    """AND de duas formas lineares -> forma bilinear (expansao do produto)."""
    K.and_ += 1
    fa, da = la; fb, db = lb
    mask = 0
    i = 0
    while fa:
        if fa & 1:
            g = fb; j = 0
            while g:
                if g & 1: mask ^= 1 << (i*m + j)
                g >>= 1; j += 1
        fa >>= 1; i += 1
    return (mask, max(da, db))

def escolar(K, A, B, m):
    n = len(A)
    cols = [[] for _ in range(2*n - 1)]
    for i in range(n):
        for j in range(n):
            cols[i + j].append(produto_and(K, A[i], B[j], m))
    return [soma_arvore(K, c) for c in cols]

def karatsuba(K, A, B, m, limiar):
    """Karatsuba recursivo; usa o escolar quando len <= limiar."""
    n = len(A)
    if n <= limiar: return escolar(K, A, B, m)
    k = (n + 1) // 2; l = n - k
    A0, A1, B0, B1 = A[:k], A[k:], B[:k], B[k:]
    P0 = karatsuba(K, A0, B0, m, limiar)
    P2 = karatsuba(K, A1, B1, m, limiar)
    As = [soma(K, A0[i], A1[i]) if i < l else A0[i] for i in range(k)]
    Bs = [soma(K, B0[i], B1[i]) if i < l else B0[i] for i in range(k)]
    P1 = karatsuba(K, As, Bs, m, limiar)
    # M = P1 + P0 + P2  (P0 + P2 primeiro: ficam prontos antes de P1)
    M = []
    for t in range(2*k - 1):
        s = soma(K, P0[t], P2[t]) if t < 2*l - 1 else P0[t]
        M.append(soma(K, s, P1[t]))
    D = [None] * (2*n - 1)
    for t, v in enumerate(P0): D[t] = v
    for t, v in enumerate(P2): D[2*k + t] = soma(K, D[2*k + t], v)
    for t, v in enumerate(M):  D[k + t] = soma(K, D[k + t], v)
    return D

def entradas(m):
    A = [(1 << i, 0) for i in range(m)]
    B = [(1 << j, 0) for j in range(m)]
    return A, B

def referencia(m):
    """Forma bilinear exata de cada coeficiente d_k do produto."""
    ref = [0] * (2*m - 1)
    for i in range(m):
        for j in range(m): ref[i + j] |= 1 << (i*m + j)
    return ref

# --------------------------------------------------- contagens por formula
def custo_escolar(n): return n*n, (n - 1)**2

def custo_karatsuba(n, limiar):
    if n <= limiar: return custo_escolar(n)
    k = (n + 1)//2; l = n - k
    a0, x0 = custo_karatsuba(k, limiar); a2, x2 = custo_karatsuba(l, limiar)
    return 2*a0 + a2, 2*x0 + x2 + 4*n - 4

def melhor_limiar(n):
    return min(range(1, n + 1), key=lambda t: (custo_karatsuba(n, t)[1], t))

# ------------------------------------------------ reducao com profundidades
def reducao_com_chegada(b, c, prof_d):
    """Algoritmo 1 com profundidades de chegada prof_d[j] para cada d_j."""
    m = b + 2*c; n = m - 2
    d = [(0, prof_d[j]) for j in range(2*m - 1)]
    h = [d[m + s] for s in range(n + 1)]
    P = Contador()
    x = lambda u, v: soma(P, u, v)
    C = [None]*(n + 1)
    for t in range(n, -1, -1):
        C[t] = x(h[t], C[t + 3*c]) if t + 3*c <= n else h[t]
    Cz = lambda t: C[t] if t <= n else None
    Z = [x(C[i], h[i + b + c]) for i in range(c - 1)]
    U = []
    for k in range(m):
        if k <= c - 2: U.append(x(Z[k], Cz(k + c)))
        elif k == c - 1: U.append(x(C[c - 1], Cz(2*c - 1)))
        elif k <= 2*c - 2: U.append(x(Z[k - c], Cz(k + c)))
        elif k <= b + c - 2: U.append(x(C[k - c], Cz(k + c)))
        else: U.append(C[k - c])
    r = []
    for i in range(m):
        t = x(d[i], U[i])
        r.append(x(t, U[i - b]) if i >= b else t)
    return max(v[1] for v in r), P.xor

if __name__ == "__main__":
    # verificacao simbolica para graus pequenos
    for m in list(range(2, 26)) + [32]:
        ref = referencia(m)
        for lim in range(1, m + 1):
            K = Contador(); A, B = entradas(m)
            D = karatsuba(K, A, B, m, lim)
            assert [v[0] for v in D] == ref, (m, lim)
            assert (K.and_, K.xor) == custo_karatsuba(m, lim), (m, lim, K.and_, K.xor)
    print("Karatsuba verificado simbolicamente para 2 <= m <= 25 e m = 32.")

    print("\nGrau 19, f_13,3:")
    for nome, lim in [("escolar", 19), ("Karatsuba 1 nivel", 10), ("Karatsuba 2 niveis", 5),
                      ("Karatsuba recursivo", 1)]:
        K = Contador(); A, B = entradas(19)
        D = karatsuba(K, A, B, 19, lim)
        pd = [v[1] for v in D]
        pr, gx = reducao_com_chegada(13, 3, pd)
        print(f"  {nome:22s} AND={K.and_:4d} XOR prod={K.xor:4d} prof prod=TA+{max(pd)}TX"
              f"  | mult XOR={K.xor+gx} prof=TA+{pr}TX")

    print("\nGraus 163 e 571 (contagem por formula, melhor limiar):")
    casos = [(163, 46, 440, "f_71,46"), (163, None, 571, "NIST"),
             (571, 182, 1528, "f_207,182"), (571, None, 2003, "NIST")]
    for m, c, red, nome in casos:
        t = melhor_limiar(m); a, xk = custo_karatsuba(m, t)
        ae, xe = custo_escolar(m)
        print(f"  m={m} {nome:10s} limiar={t} AND={a} XOR prod={xk}  total={xk+red}"
              f"   (escolar: AND={ae} XOR={xe} total={xe+red})")
