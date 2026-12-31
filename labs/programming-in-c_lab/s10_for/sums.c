/* sums.c: the sum of all numbers below a limit that 3 or 5 divides. */
#include <stdio.h>

int main(void)
{
    int limit;

    printf("Limit: ");
    scanf("%d", &limit);
    int sum = 0;
    /* TODO 10.3: leave out the numbers that neither 3 nor 5 divides, with continue */
    printf("Sum: %d\n", sum);
    return 0;
}
