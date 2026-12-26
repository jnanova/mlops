/* bench_mom.c: the median of medians measured (Session 19, an extension): its comparisons and time against
 * quickselect, on random keys of growing n and on inputs of several kinds. */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "qselect.h"
#include "mom.h"

static int cmp_int(const void *p, const void *q) {
    int x = *(const int *)p, y = *(const int *)q;
    return (x > y) - (x < y);
}

static double median_of(double *t, int m) {
    qsort(t, (size_t)m, sizeof t[0], cmp_double_);
    return t[m / 2];
}

#define RUNS 5

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int *k = cmalloc(10000000 * sizeof *k), *a = cmalloc(10000000 * sizeof *a);
    if (k == NULL || a == NULL) {
        printf("out of memory\n");
        return 1;
    }

    printf("the median of n random keys below 2^31 (seed 67): the median of medians against quickselect\n"
           "with three-way partitioning; c/n: comparisons a key (quickselect3: mean of %d runs);\n"
           "times: median of %d runs\n", RUNS, RUNS);
    printf("%9s %8s %8s %10s %11s\n", "n", "mom c/n", "qs3 c/n", "mom ms", "qs3 ms");
    rng_seed(67);
    for (size_t n = 10000; n <= 10000000; n *= 10) {
        for (size_t i = 0; i < n; i++)
            k[i] = (int)(rng_next() >> 33);
        double tm[RUNS], t3[RUNS];
        long long cm = 0, c3 = 0;
        int vm = 0, v3 = 0;
        for (int r = 0; r < RUNS; r++) {
            memcpy(a, k, n * sizeof *a);
            cm = 0;                                      /* no random numbers: the same count every run */
            double t0 = now();
            vm = mom_select(a, 0, n, n / 2, &cm);
            tm[r] = now() - t0;
            memcpy(a, k, n * sizeof *a);
            t0 = now();
            v3 = quickselect3(a, n, n / 2, &c3);
            t3[r] = now() - t0;
        }
        if (vm != v3) {
            printf("mom_select and quickselect3 differ\n");
            return 1;
        }
        printf("%9zu %8.2f %8.2f %10.2f %11.2f\n", n, (double)cm / (double)n, (double)c3 / RUNS / (double)n,
               1e3 * median_of(tm, RUNS), 1e3 * median_of(t3, RUNS));
    }

    printf("\nthe median of n = 1000000 keys of several kinds (seed 68): comparisons a key; quickselect\n"
           "with Lomuto's partition is not run on the last two, where it needs of the order of n^2\n");
    printf("%-26s %8s %8s %8s\n", "input", "mom", "qs3", "lomuto");
    size_t n = 1000000;
    rng_seed(68);
    const char *kinds[] = {"random below 2^31", "increasing 0 .. n-1", "decreasing n-1 .. 0", "up then down",
                           "keys 0 .. 9", "all keys equal"};
    for (int kind = 0; kind < 6; kind++) {
        for (size_t i = 0; i < n; i++)
            k[i] = kind == 0 ? (int)(rng_next() >> 33) : kind == 1 ? (int)i : kind == 2 ? (int)(n - 1 - i)
                 : kind == 3 ? (int)(i < n / 2 ? i : n - 1 - i) : kind == 4 ? (int)rng_below(10) : 7;
        long long cm = 0, c3 = 0, cl = 0;
        memcpy(a, k, n * sizeof *a);
        int vm = mom_select(a, 0, n, n / 2, &cm);
        memcpy(a, k, n * sizeof *a);
        int v3 = quickselect3(a, n, n / 2, &c3);
        memcpy(a, k, n * sizeof *a);
        qsort(a, n, sizeof *a, cmp_int);
        if (vm != a[n / 2] || v3 != a[n / 2]) {
            printf("mom_select, quickselect3 and qsort differ\n");
            return 1;
        }
        if (kind < 4) {
            memcpy(a, k, n * sizeof *a);
            quickselect(a, n, n / 2, &cl);
            printf("%-26s %8.2f %8.2f %8.2f\n", kinds[kind], (double)cm / (double)n, (double)c3 / (double)n,
                   (double)cl / (double)n);
        } else {
            printf("%-26s %8.2f %8.2f %8s\n", kinds[kind], (double)cm / (double)n, (double)c3 / (double)n, "-");
        }
    }
    cfree(a);
    cfree(k);
    return 0;
}
