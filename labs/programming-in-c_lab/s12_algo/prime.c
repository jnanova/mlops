/* prime.c: says whether a number is prime. */
#include <stdio.h>

int main(void)
{
    int n;

    printf("A whole number: ");
    scanf("%d", &n);
    /* TODO 12.2: look for the smallest divisor d with d * d <= n */
    int divisor = 0;
    if (n < 2) {
        printf("%d is not a prime number\n", n);
    } else if (divisor == 0) {
        printf("%d is a prime number\n", n);
    } else {
        printf("%d = %d x %d\n", n, divisor, n / divisor);
    }
    return 0;
}
