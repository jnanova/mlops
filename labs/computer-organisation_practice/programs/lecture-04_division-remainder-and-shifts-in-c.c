#include <stdio.h>
#include <stdint.h>

int main(void)
{
    int32_t x = -7;
    printf("-7 / 2 = %d   -7 %% 2 = %d   -7 >> 1 = %d\n", x / 2, x % 2, x >> 1);
    uint32_t u = (uint32_t)x;                   /* the bits of -7 */
    printf("logical:    0x%08X >> 1 = 0x%08X\n", u, u >> 1);
    printf("arithmetic: 0x%08X >> 1 = 0x%08X\n", u, (uint32_t)(x >> 1));
    uint8_t a = 200, b = 100;
    uint8_t s = (uint8_t)(a + b);               /* the sum kept to 8 bits */
    printf("200 + 100 in 8 bits = %u, carry out = %d\n", (unsigned)s, s < a);
    int32_t p = 100000;
    int64_t full = (int64_t)p * p;              /* the product needs 64 bits */
    printf("100000 * 100000 = %lld: high word 0x%08X, low word 0x%08X\n",
           (long long)full, (uint32_t)((uint64_t)full >> 32), (uint32_t)full);
    /* x / 10 by a multiplication and a shift */
    uint32_t v = 4294967295u;
    printf("%u / 10 = %u = (x * 0xCCCCCCCD) >> 35 = %u\n", v, v / 10,
           (uint32_t)(((uint64_t)v * 0xCCCCCCCDu) >> 35));
    return 0;
}
