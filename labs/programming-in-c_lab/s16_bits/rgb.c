/* rgb.c: the three parts of a colour in one 32-bit number, as in #FF8000. */
#include <stdint.h>
#include <stdio.h>

/* Red goes to the bits 16 to 23, green to the bits 8 to 15, and blue to the bits 0 to 7. */
uint32_t pack(uint8_t red, uint8_t green, uint8_t blue)
{
    /* TODO 16.7: shift each part to its place, and join the three with | */
    return red + green + blue;
}

/* The part of the colour that begins at the bit shift: 16 for red, 8 for green, 0 for blue. */
uint8_t part(uint32_t colour, int shift)
{
    /* TODO 16.8: shift the part to the right end, and keep 8 bits */
    return colour + shift;
}

int main(void)
{
    uint32_t orange = pack(255, 128, 0);
    uint32_t dark = pack(part(orange, 16) / 2, part(orange, 8) / 2, part(orange, 0) / 2);

    printf("orange:         #%06X\n", (unsigned int)orange);
    printf("half as bright: #%06X\n", (unsigned int)dark);
    return 0;
}
