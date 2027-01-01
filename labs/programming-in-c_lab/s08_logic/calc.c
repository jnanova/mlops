/* calc.c: a calculator for one operation, such as 12 * 7. */
#include <stdio.h>

int main(void)
{
    double x, y;
    char op;

    printf("Two numbers with an operator between them: ");
    scanf("%lf %c %lf", &x, &op, &y);
    /* TODO 8.4: choose the operation; report division by zero and an unknown operator */
    return 0;
}
