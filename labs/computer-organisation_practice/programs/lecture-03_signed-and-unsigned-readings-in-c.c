#include <stdio.h>
#include <stdint.h>
#include <inttypes.h>

/* print the 8 bits of u, most significant first */
static void bits8(uint8_t u)
{
    for (int i = 7; i >= 0; i--)
        putchar('0' + ((u >> i) & 1));
}

int main(void)
{
    int8_t vals[] = {6, -6, 127, -128, -1, -100};
    for (int i = 0; i < 6; i++) {
        uint8_t u = (uint8_t)vals[i];  /* the same 8 bits, read as unsigned */
        printf("%5d  ", vals[i]);
        bits8(u);
        printf("  0x%02X  unsigned %3u\n", (unsigned)u, (unsigned)u);
    }
    int8_t a = -6;
    int16_t b = a;                     /* sign extension */
    uint8_t c = 250;
    uint16_t d = c;                    /* zero extension */
    printf("int8 -6 -> int16 0x%04X; uint8 250 -> uint16 0x%04X\n",
           (unsigned)(uint16_t)b, (unsigned)d);
    int32_t m = -6;
    printf("the 32 bits of -6: 0x%08" PRIX32 " = %" PRIu32 " unsigned\n", (uint32_t)m,
           (uint32_t)m);
    int x = -1;
    unsigned y = 1;
    /* what C does with x < y */
    printf("-1 < 1u is %s\n", ((unsigned)x < y) ? "true" : "false");
    return 0;
}
