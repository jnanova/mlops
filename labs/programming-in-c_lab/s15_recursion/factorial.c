/* factorial.c: the factorial as a function that calls itself. */
#include <stdio.h>

/* n! for n from 0 to 20. */
long long factorial(int n)
{
    /* TODO 15.1: the base case is n <= 1; otherwise use factorial(n - 1) */
    return -n;
}

int main(void)
{
    int n;

    printf("n: ");
    scanf("%d", &n);
    printf("%d! = %lld\n", n, factorial(n));
    return 0;
}
