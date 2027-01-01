/* quadratic.c: the real solutions of a x^2 + b x + c = 0. */
#include <math.h>
#include <stdio.h>

int main(void)
{
    double a, b, c;

    printf("a, b and c: ");
    scanf("%lf %lf %lf", &a, &b, &c);
    if (a == 0) {
        /* TODO 7.7: the equation is b x + c = 0 */
        printf("not a quadratic equation\n");
    } else {
        double d = b * b - 4 * a * c;
        /* TODO 7.6: three cases for the discriminant d */
        printf("d = %f\n", d);
    }
    return 0;
}
