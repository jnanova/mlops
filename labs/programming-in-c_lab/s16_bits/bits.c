/* bits.c: what the bit operators do. */
#include <stdint.h>
#include <stdio.h>

/* Prints the 8 bits of x, the highest first. */
void print_bits(uint8_t x)
{
    /* TODO 16.1: shift each bit to the last place, and cut off the others with & 1 */
    (void)x;
}

/* Prints a name, the bits of x and its value. */
void show(const char name[], uint8_t x)
{
    printf("%-8s", name);
    print_bits(x);
    printf("%6d\n", x);
}

int main(void)
{
    uint8_t a, b;

    printf("Two numbers from 0 to 255: ");
    scanf("%hhu %hhu", &a, &b);
    printf("\n");
    show("a", a);
    show("b", b);
    show("a & b", a & b);
    show("a | b", a | b);
    show("a ^ b", a ^ b);
    show("~a", (uint8_t)~a);
    show("a << 1", (uint8_t)(a << 1));
    show("a >> 1", a >> 1);
    return 0;
}
