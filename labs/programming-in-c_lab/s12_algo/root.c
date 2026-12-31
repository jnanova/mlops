/* root.c: square roots by Newton's method. */
#include <math.h>
#include <stdio.h>

int main(void)
{
    double a;

    printf("A positive number: ");
    if (scanf("%lf", &a) != 1 || a <= 0) {
        printf("not a positive number\n");
        return 1;
    }
    double x = a;
    int steps = 0;
    /* TODO 12.3: improve x until x * x is close to a; print every step */
    printf("Root: %.12f after %d steps\n", x, steps);
    return 0;
}
