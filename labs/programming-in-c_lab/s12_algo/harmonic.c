/* harmonic.c: the sum 1 + 1/2 + 1/3 + ... + 1/n. The starter version has a mistake that the compiler cannot see. */
#include <stdio.h>

int main(void)
{
    int n;
    double sum = 0;

    printf("n: ");
    scanf("%d", &n);
    for (int i = 1; i <= n; i++) {
        /* TODO 12.5: find the mistake with gdb and repair this line */
        double term = 1 / i;
        sum += term;
    }
    printf("Sum: %.6f\n", sum);
    return 0;
}
