/* sum.c: 1 + 2 + ... + n with a loop. */
#include <stdio.h>

int main(void)
{
    int n;

    printf("n: ");
    scanf("%d", &n);
    /* TODO 9.1: add the numbers from 1 to n */
    int sum = 0;
    printf("1 + 2 + ... + %d = %d\n", n, sum);
    return 0;
}
