/* fib.c: the Fibonacci numbers 0 1 1 2 3 5 8 ..., by recursion and by a loop. */
#include <stdio.h>

long long calls = 0;                /* how often fib was called */

/* The n-th Fibonacci number, exactly as in its definition. */
long long fib(int n)
{
    calls++;
    /* TODO 15.6: fib(0) is 0, fib(1) is 1, and every other one is the sum of the two before it */
    return -n;
}

/* The same number, with a loop that keeps the last two numbers. */
long long fib_loop(int n)
{
    /* TODO 15.7: start with a = 0 and b = 1, and move both one place on in every round */
    return -n;
}

int main(void)
{
    int n;

    printf("n: ");
    scanf("%d", &n);
    printf("With the loop:   %lld\n", fib_loop(n));
    if (n <= 40) {
        printf("By recursion:    %lld\n", fib(n));
        printf("Calls of fib:    %lld\n", calls);
    }
    return 0;
}
