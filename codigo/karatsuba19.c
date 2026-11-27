#include <stdint.h>
#include <stdio.h>

#define M      19
#define K      10                 /* k = ceil(19/2), l = 9 */
#define MASK19 0x7FFFFu
#define MASKK  0x3FFu

/* Produto escolar sem vai-um de dois polinomios com ate n coeficientes. */
static uint64_t clmul(uint32_t a, uint32_t b, int n)
{
    uint64_t d = 0;
    for (int i = 0; i < n; i++)
        d ^= ((uint64_t)b << i) & (0 - (uint64_t)((a >> i) & 1u));
    return d;
}

/* Um nivel de Karatsuba: A = A1 x^10 + A0, B = B1 x^10 + B0. */
static uint64_t karatsuba19(uint32_t a, uint32_t b)
{
    uint32_t a0 = a & MASKK, a1 = a >> K;
    uint32_t b0 = b & MASKK, b1 = b >> K;
    uint64_t p0 = clmul(a0, b0, K);               /* A0 B0               */
    uint64_t p2 = clmul(a1, b1, M - K);           /* A1 B1               */
    uint64_t p1 = clmul(a0 ^ a1, b0 ^ b1, K);     /* (A0+A1)(B0+B1)      */
    uint64_t mid = p1 ^ p0 ^ p2;                  /* M = A0 B1 + A1 B0   */
    return p0 ^ (mid << K) ^ (p2 << (2 * K));
}

/* Reducao modulo f(x) = x^19 + x^16 + x^13 + x^3 + 1 (forma fechada). */
static uint32_t red19(uint64_t d)
{
    uint32_t L = (uint32_t)(d & MASK19), H = (uint32_t)(d >> M);
    uint32_t C = H ^ (H >> 9);
    uint32_t Q = C ^ (C >> 3) ^ (H >> 16);
    uint32_t U = Q ^ (Q << 3);
    return (L ^ U ^ (U << 13)) & MASK19;
}

int main(void)
{
    uint32_t a = 0x44885, b = 0x29532;
    uint64_t d = karatsuba19(a, b);
    printf("D = 0x%010llX\n", (unsigned long long)d);   /* 0x0AE46F48FA */
    printf("R = 0x%05X\n", red19(d));                   /* 0x7426C      */
    /* conferencia exaustiva parcial contra o produto escolar */
    for (uint32_t x = 1; x < (1u << 19); x += 977)
        for (uint32_t y = 1; y < (1u << 19); y += 1013)
            if (karatsuba19(x, y) != clmul(x, y, M)) { puts("ERRO"); return 1; }
    puts("ok");
    return 0;
}
