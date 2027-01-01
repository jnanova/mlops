/* pi.c: pi from the series 4 (1 - 1/3 + 1/5 - 1/7 + ...). */
#include <stdio.h>

int main(void)
{
    double tolerance;

    printf("Stop when a term is smaller than: ");
    scanf("%lf", &tolerance);
    double sum = 0;
    long terms = 0;
    /* TODO 12.4: add the terms with alternating signs until one is smaller than the tolerance */
    sum = tolerance;
    printf("%.10f after %ld terms\n", sum, terms);
    return 0;
}
