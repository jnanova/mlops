/* wrap.c: an unsigned int goes round like the milometer of a car. */
#include <limits.h>
#include <stdio.h>

int main(void)
{
    unsigned int largest = UINT_MAX;
    unsigned int zero = 0;

    /* TODO 4.4: print one more than the largest value and one less than zero */
    printf("%u %u\n", largest, zero);
    return 0;
}
