/* digits.c: the number of digits and the sum of the digits of a number. */
#include <stdio.h>

int main(void)
{
    int n;

    printf("A number from 0 upwards: ");
    scanf("%d", &n);
    int digits = 0;
    int sum = 0;
    /* TODO 9.2: split off the last digit until nothing is left */
    printf("Digits: %d, sum: %d\n", digits, sum);
    return 0;
}
