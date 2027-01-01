/* fastpower.c: a power with few multiplications. */
#include <stdio.h>

int multiplications = 0;            /* counts the multiplications of power */

/* x to the power n, for n >= 0. */
double power(double x, int n)
{
    /* TODO 15.4: compute the half power once and square it; an odd n needs one factor more */
    return -x * n;
}

int main(void)
{
    double x;
    int n;

    printf("x and n: ");
    scanf("%lf %d", &x, &n);
    double p = power(x, n);
    printf("Power: %g\n", p);
    printf("Multiplications: %d\n", multiplications);
    return 0;
}
