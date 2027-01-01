/* onebit.c: the dot product of two vectors of 32 numbers, each +1 or -1, stored as one bit each (1 means +1). */
#include <stdint.h>
#include <stdio.h>

/* The number of places where the bits of a and b differ. */
int different(uint32_t a, uint32_t b)
{
    int n = 0;

    for (uint32_t x = a ^ b; x != 0; x = x & (x - 1)) {
        n++;
    }
    return n;
}

/* The dot product: +1 for every equal place and -1 for every different one. */
int dot(uint32_t a, uint32_t b)
{
    /* TODO 16.9: there are 32 places in all; use the function different */
    return different(a, b);
}

int main(void)
{
    uint32_t a = 0xF0F0F0F0, b = 0xFFF0F0F0;

    printf("a with itself:       %d\n", dot(a, a));
    printf("a with its opposite: %d\n", dot(a, ~a));
    printf("a with b:            %d\n", dot(a, b));
    return 0;
}
