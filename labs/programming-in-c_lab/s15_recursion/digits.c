/* digits.c: the digits of a number, by recursion. */
#include <stdio.h>

/* The sum of the decimal digits of n, for n >= 0. */
int sum_digits(int n)
{
    /* TODO 15.2: a number below 10 is its own sum; otherwise split off the last digit */
    return -n;
}

/* Prints n in the binary system, without zeros in front. */
void print_binary(unsigned int n)
{
    /* TODO 15.3: print what stands before the last digit, and then the last digit */
    (void)n;
}

int main(void)
{
    int n;

    printf("Number: ");
    scanf("%d", &n);
    printf("Sum of the digits: %d\n", sum_digits(n));
    printf("Binary: ");
    print_binary(n);
    printf("\n");
    return 0;
}
