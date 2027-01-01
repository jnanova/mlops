/* sieve.c: all prime numbers up to a limit, with the sieve of Eratosthenes.    ./sieve 100 */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

/* An array with the indexes 0 to n: the element with index i says whether i is a multiple that was crossed out, or
 * less than 2. NULL if there is no memory. */
bool *sieve(int n)
{
    /* TODO 32.6: calloc gives n + 1 elements that are false; cross out 0, 1 and the multiples of each prime */
    (void)n; return NULL;
}

int main(int argc, char *argv[])
{
    int n = argc > 1 ? atoi(argv[1]) : 0;
    int primes = 0, last = 0;

    if (n < 2) {
        fprintf(stderr, "usage: sieve LIMIT\n");
        return 1;
    }
    bool *out = sieve(n);
    if (out == NULL) {
        fprintf(stderr, "sieve: no memory\n");
        return 1;
    }
    for (int i = 0; i <= n; i++) {
        if (!out[i]) {
            primes++;
            last = i;
        }
    }
    printf("primes up to %d: %d, the largest is %d\n", n, primes, last);
    free(out);
    return 0;
}
