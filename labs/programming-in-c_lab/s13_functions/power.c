/* power.c: a power with a whole exponent, computed by a loop. */
#include <stdio.h>

/* x to the power n, also for negative n. */
double power(double x, int n)
{
    /* TODO 13.3: multiply |n| factors x; for a negative n return 1 divided by the product */
    return x * n;
}

int main(void)
{
    double amount = 10000 * power(1.07, 10);

    printf("2 to the power 10:  %g\n", power(2, 10));
    printf("2 to the power -3:  %g\n", power(2, -3));
    printf("10000 rupees at 7 per cent after 10 years: %.2f\n", amount);
    return 0;
}
