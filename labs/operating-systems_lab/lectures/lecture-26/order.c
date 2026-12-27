/* order.c: the sum of 32 million ints, read in order and in a random order */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

int main(void) {
    size_t n = 32u << 20;               /* 128 MiB of ints: much larger than the caches */
    int *a = malloc(n * sizeof *a);
    unsigned *idx = malloc(n * sizeof *idx);
    for (size_t i = 0; i < n; i++)
        a[i] = 1, idx[i] = (unsigned)i;
    srand(1);
    for (size_t i = n - 1; i > 0; i--) {
        size_t j = ((size_t)rand() << 16 ^ (size_t)rand()) % (i + 1);
        unsigned t = idx[i];
        idx[i] = idx[j], idx[j] = t;
    }
    long s1 = 0, s2 = 0, s3 = 0;
    double t0 = now();
    for (size_t i = 0; i < n; i++)
        s1 += a[i];
    double t1 = now();
    for (size_t i = 0; i < n; i++)
        s2 += a[(idx[i >> 4] & ~15u) | (i & 15)];   /* a random line, then all 16 of its ints in turn */
    double t2 = now();
    for (size_t i = 0; i < n; i++)
        s3 += a[idx[i]];                /* at random */
    double t3 = now();
    printf("in order:       %6.1f ms (sum %ld)\n", (t1 - t0) * 1e3, s1);
    printf("random lines:   %6.1f ms (sum %ld)\n", (t2 - t1) * 1e3, s2);   /* whole lines, in random order */
    printf("random:         %6.1f ms (sum %ld)\n", (t3 - t2) * 1e3, s3);
    return 0;
}
