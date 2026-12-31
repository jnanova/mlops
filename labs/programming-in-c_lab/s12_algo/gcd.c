/* gcd.c: the greatest common divisor by Euclid's algorithm. */
#include <stdio.h>

int main(void)
{
    int a, b;

    printf("Two positive whole numbers: ");
    scanf("%d %d", &a, &b);
    /* TODO 12.1: replace (a, b) by (b, a % b) until b is 0 */
    printf("Greatest common divisor: %d\n", a);
    return 0;
}
