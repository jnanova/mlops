/* collatz.c: halve an even number, or multiply an odd one by 3 and add 1, until 1 is reached. */
#include <stdio.h>

int main(void)
{
    long long n;

    printf("Start: ");
    scanf("%lld", &n);
    int steps = 0;
    long long highest = n;
    /* TODO 9.5: follow the rule and count the steps */
    printf("%d steps, highest value %lld\n", steps, highest);
    return 0;
}
