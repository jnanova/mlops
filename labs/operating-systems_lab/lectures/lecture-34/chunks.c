/* chunks.c: the primes below 2 million again, taken from a shared counter in chunks of different sizes */
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <time.h>

#define N 2000000
static long chunk;                      /* the size of the chunks of this run */
static atomic_long next, takes;         /* the next number to hand out; how many chunks were taken */

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static int is_prime(long n) {
    if (n < 2)
        return 0;
    for (long d = 2; d * d <= n; d++)
        if (n % d == 0)
            return 0;
    return 1;
}

static void *count(void *arg) {
    long found = 0;
    for (long lo; (lo = atomic_fetch_add(&next, chunk)) < N;) {
        atomic_fetch_add_explicit(&takes, 1, memory_order_relaxed);
        for (long n = lo; n < lo + chunk && n < N; n++)
            found += is_prime(n);
    }
    return arg == NULL ? (void *)found : NULL;
}

static double run(int nthreads, long size, long *primes) {     /* the best of 3 runs */
    double best = 1e9;
    for (int r = 0; r < 3; r++) {
        pthread_t t[64];
        chunk = size;
        atomic_store(&next, 0);
        atomic_store(&takes, 0);
        double t0 = now();
        for (int i = 0; i < nthreads; i++)
            pthread_create(&t[i], NULL, count, NULL);
        *primes = 0;
        for (int i = 0; i < nthreads; i++) {
            void *r;
            pthread_join(t[i], &r);
            *primes += (long)r;
        }
        double s = now() - t0;
        best = s < best ? s : best;
    }
    return best;
}

int main(void) {
    long p, sizes[] = {1, 10, 100, 1000, 10000, 100000, 250000, 500000};
    int counts[] = {1, 2, 3, 4, 8, 16, 64};
    printf("4 threads\n%10s %8s %10s\n", "chunk", "chunks", "time (s)");
    for (int i = 0; i < 8; i++) {
        double s = run(4, sizes[i], &p);
        printf("%10ld %8ld %10.3f\n", sizes[i], atomic_load(&takes), s);
    }
    printf("chunks of 1000\n%10s %10s %8s\n", "threads", "time (s)", "speed-up");
    double one = 0;
    for (int i = 0; i < 7; i++) {
        double s = run(counts[i], 1000, &p);
        if (i == 0)
            one = s;
        printf("%10d %10.3f %8.2f\n", counts[i], s, one / s);
    }
    printf("%ld primes\n", p);
    return 0;
}
