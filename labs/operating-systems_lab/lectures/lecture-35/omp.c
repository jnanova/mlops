/* omp.c: the primes below 2 million counted by a parallel loop of OpenMP, with two schedules */
#include <omp.h>
#include <stdio.h>

#define N 2000000

static int is_prime(long n) {
    if (n < 2)
        return 0;
    for (long d = 2; d * d <= n; d++)
        if (n % d == 0)
            return 0;
    return 1;
}

int main(void) {
    long found = 0;
    double t0 = omp_get_wtime();
    #pragma omp parallel for reduction(+ : found) schedule(static)
    for (long n = 0; n < N; n++)
        found += is_prime(n);
    double t1 = omp_get_wtime();
    printf("%d threads, schedule(static):       %ld primes in %.3f s\n", omp_get_max_threads(), found, t1 - t0);

    found = 0;
    t0 = omp_get_wtime();
    #pragma omp parallel for reduction(+ : found) schedule(dynamic, 1000)
    for (long n = 0; n < N; n++)
        found += is_prime(n);
    t1 = omp_get_wtime();
    printf("%d threads, schedule(dynamic, 1000): %ld primes in %.3f s\n", omp_get_max_threads(), found, t1 - t0);
    return 0;
}
