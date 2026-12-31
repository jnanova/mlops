/* primes.c: prime numbers, found by functions that use each other. */
#include <stdbool.h>
#include <stdio.h>

/* true if n is a prime number. */
bool is_prime(int n)
{
    /* TODO 13.4: use the loop of Session 12, and return as soon as the answer is known */
    return n < 0;
}

/* How many prime numbers there are from 1 to limit. */
int count_primes(int limit)
{
    /* TODO 13.5: call is_prime for every number */
    return -limit;
}

int main(void)
{
    int limit;

    printf("Limit: ");
    scanf("%d", &limit);
    printf("Prime numbers up to %d: %d\n", limit, count_primes(limit));
    return 0;
}
