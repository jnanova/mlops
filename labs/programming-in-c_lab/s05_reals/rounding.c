/* rounding.c: four ways from a real number to a whole one. */
#include <math.h>
#include <stdio.h>

int main(void)
{
    double x;

    printf("A real number: ");
    scanf("%lf", &x);
    /* TODO 5.5: print x cut off, rounded down, rounded up, rounded, and rounded to 2 decimals */
    printf("%f\n", x);
    return 0;
}
