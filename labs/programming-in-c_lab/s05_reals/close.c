/* close.c: two ways to compare real numbers. */
#include <math.h>
#include <stdio.h>

int main(void)
{
    double a, b;

    printf("Two real numbers: ");
    scanf("%lf %lf", &a, &b);
    double root = sqrt(a);
    /* TODO 5.4: compare root * root with b, exactly and with a tolerance of 0.000000001 */
    int equal = 0, close = 0;
    printf("sqrt(%g) squared equals %g: %d\n", a, b, equal);
    printf("sqrt(%g) squared is close to %g: %d\n", a, b, close);
    return 0;
}
