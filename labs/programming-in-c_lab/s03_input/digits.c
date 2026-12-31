/* digits.c: the digits of a number from 100 to 999. */
#include <stdio.h>

int main(void)
{
    int n;

    printf("A number from 100 to 999: ");
    scanf("%d", &n);
    /* TODO 3.4: take the number apart, and put it together the other way round */
    int sum = 0, reversed = 0;
    printf("Sum of the digits: %d\n", sum);
    printf("Reversed: %03d\n", reversed);
    return 0;
}
