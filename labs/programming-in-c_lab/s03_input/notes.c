/* notes.c: an amount in the fewest notes and coins of 500, 100, 10 and 1 rupees. */
#include <stdio.h>

int main(void)
{
    int amount;

    printf("Amount in rupees: ");
    scanf("%d", &amount);
    /* TODO 3.6: count the notes and coins, from the largest to the smallest */
    int n500 = 0, n100 = 0, n10 = 0, n1 = amount;
    printf("500: %d\n100: %d\n 10: %d\n  1: %d\n", n500, n100, n10, n1);
    return 0;
}
