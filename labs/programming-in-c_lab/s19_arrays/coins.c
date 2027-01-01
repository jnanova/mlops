/* coins.c: in how many ways can an amount be paid with coins of 1, 2, 5 and 10 rupees? */
#include <stdio.h>

int main(void)
{
    enum { MAX = 1000 };
    const int COIN[] = {1, 2, 5, 10};
    long long ways[MAX + 1] = {1};      /* ways[0] is 1: nothing can be paid in one way, with no coin */
    int amount;

    printf("Amount from 0 to 1000: ");
    scanf("%d", &amount);
    /* TODO 19.5: for every coin c, and for every x from c to amount: ways[x] grows by ways[x - c] */
    (void)COIN;
    printf("Ways to pay it: %lld\n", ways[amount]);
    return 0;
}
