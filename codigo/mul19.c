#include <stdint.h>
#include <stdio.h>

#define M      19
#define MASK19 0x7FFFFu

/* Produto sem vai-um (escolar), em tempo constante. */
static uint64_t clmul19(uint32_t a, uint32_t b)
{
    uint64_t d = 0;
    for (int i = 0; i < M; i++) {
        uint64_t bit = (a >> i) & 1u;
        d ^= ((uint64_t)b << i) & (0 - bit);   /* soma x^i B se a_i = 1 */
    }
    return d;
}

/* Reducao modulo f(x) = x^19 + x^16 + x^13 + x^3 + 1  (b = 13, c = 3). */
static uint32_t red19(uint64_t d)
{
    uint32_t L = (uint32_t)(d & MASK19);   /* d_0 ... d_18           */
    uint32_t H = (uint32_t)(d >> M);       /* h_0 ... h_17           */
    uint32_t C = H ^ (H >> 9);             /* pentes, passo 3c = 9   */
    uint32_t Q = C ^ (C >> 3) ^ (H >> 16); /* quociente              */
    uint32_t U = Q ^ (Q << 3);             /* U = (1 + x^3) Q        */
    return (L ^ U ^ (U << 13)) & MASK19;   /* R = L + U + x^13 U     */
}

uint32_t mul19(uint32_t a, uint32_t b) { return red19(clmul19(a, b)); }

int main(void)
{
    uint32_t a = 0x44885, b = 0x29532;    /* A e B do exemplo */
    uint64_t d = clmul19(a, b);
    printf("D = 0x%010llX\n", (unsigned long long)d);   /* 0x0AE46F48FA */
    printf("R = 0x%05X\n", red19(d));                   /* 0x7426C      */
    return 0;
}
