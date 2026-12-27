/* balance.c: count the primes below 2 million on 4 threads, with the numbers shared out in three ways */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <time.h>

#define N 2000000
#define T 4
static int mode;                        /* 0: four blocks; 1: dealt out like cards; 2: chunks taken from a counter */
static atomic_long next;                /* for mode 2: the first number of the next chunk */
static double start, finish[T];

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static int is_prime(long n) {           /* trial division: slower for larger n, so the work is uneven */
    if (n < 2)
        return 0;
    for (long d = 2; d * d <= n; d++)
        if (n % d == 0)
            return 0;
    return 1;
}

static void *count(void *arg) {
    int me = (int)(long)arg;
    long found = 0;
    if (mode == 0)                      /* blocks: the numbers from me*N/T up to (me+1)*N/T */
        for (long n = (long)me * N / T; n < (long)(me + 1) * N / T; n++)
            found += is_prime(n);
    else if (mode == 1)                 /* cyclic: me, me + T, me + 2T, ... */
        for (long n = me; n < N; n += T)
            found += is_prime(n);
    else                                /* dynamic: take the next 1000 numbers until none are left */
        for (long lo; (lo = atomic_fetch_add(&next, 1000)) < N;)
            for (long n = lo; n < lo + 1000 && n < N; n++)
                found += is_prime(n);
    finish[me] = now() - start;
    return (void *)found;
}

int main(void) {
    const char *names[] = {"blocks", "cyclic", "dynamic"};
    for (mode = 0; mode < 3; mode++) {
        pthread_t t[T];
        long total = 0;
        atomic_store(&next, 0);
        start = now();
        for (long i = 0; i < T; i++)
            pthread_create(&t[i], NULL, count, (void *)i);
        for (int i = 0; i < T; i++) {
            void *r;
            pthread_join(t[i], &r);
            total += (long)r;
        }
        double all = now() - start;
        printf("%-8s %ld primes in %.3f s; the threads finished at", names[mode], total, all);
        for (int i = 0; i < T; i++)
            printf(" %.3f", finish[i]);
        printf("\n");
    }
    return 0;
}
