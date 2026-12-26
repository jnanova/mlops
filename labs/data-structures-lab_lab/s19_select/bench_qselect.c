/* bench_qselect.c: selection measured (Session 19): quickselect against sorting, its comparisons against the rank
 * and the theory, Lomuto's against three-way partitioning when keys repeat, percentiles of the latencies of a model
 * server, and the k largest by selection against the heap of Session 14. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "heap.h"
#include "qselect.h"

static long long qcompares;                      /* the calls of the comparison functions given to qsort */

static int cmp_int(const void *p, const void *q) {
    int x = *(const int *)p, y = *(const int *)q;
    qcompares++;
    return (x > y) - (x < y);
}

static double median_of(double *t, int m) {
    qsort(t, (size_t)m, sizeof t[0], cmp_double_);
    return t[m / 2];
}

#define RUNS 5
#define RRUNS 50                                 /* runs for each rank: the counts vary from run to run */

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int *k = cmalloc(10000000 * sizeof *k), *a = cmalloc(10000000 * sizeof *a);
    if (k == NULL || a == NULL) {
        printf("out of memory\n");
        return 1;
    }

    printf("the median of n random keys below 2^31 (seed 63): quickselect with Lomuto's partition\n"
           "and with three-way partitioning, against qsort; c/n: comparisons a key, mean of %d runs;\n"
           "times: median of %d runs\n", RUNS, RUNS);
    printf("%9s %8s %8s %11s %11s %10s\n", "n", "c/n", "c/n 3way", "select ms", "select3 ms", "qsort ms");
    rng_seed(63);
    for (size_t n = 10000; n <= 10000000; n *= 10) {
        for (size_t i = 0; i < n; i++)
            k[i] = (int)(rng_next() >> 33);
        double t1[RUNS], t3[RUNS], tq[RUNS];
        long long c1 = 0, c3 = 0;
        int v1 = 0, v3 = 0;
        for (int r = 0; r < RUNS; r++) {
            memcpy(a, k, n * sizeof *a);
            double t0 = now();
            v1 = quickselect(a, n, n / 2, &c1);
            t1[r] = now() - t0;
            memcpy(a, k, n * sizeof *a);
            t0 = now();
            v3 = quickselect3(a, n, n / 2, &c3);
            t3[r] = now() - t0;
            memcpy(a, k, n * sizeof *a);
            t0 = now();
            qsort(a, n, sizeof *a, cmp_int);
            tq[r] = now() - t0;
        }
        if (v1 != a[n / 2] || v3 != a[n / 2]) {
            printf("quickselect and qsort differ\n");
            return 1;
        }
        printf("%9zu %8.2f %8.2f %11.2f %11.2f %10.2f\n", n, (double)c1 / RUNS / (double)n,
               (double)c3 / RUNS / (double)n, 1e3 * median_of(t1, RUNS), 1e3 * median_of(t3, RUNS),
               1e3 * median_of(tq, RUNS));
    }

    printf("\nthe comparisons of quickselect (Lomuto) against the rank k: n = 100000 random keys\n"
           "(seed 64), mean of %d runs; theory for a = k/n: 2 + 2 (a ln(1/a) + (1-a) ln(1/(1-a)))\n", RRUNS);
    printf("%8s %9s %10s %8s\n", "k/n", "k", "c/n", "theory");
    size_t n = 100000;
    rng_seed(64);
    for (size_t i = 0; i < n; i++)
        k[i] = (int)(rng_next() >> 33);
    const double frac[] = {0, 0.001, 0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99, 0.999, 1};
    for (int j = 0; j < 13; j++) {
        size_t rank = frac[j] >= 1 ? n - 1 : (size_t)(frac[j] * (double)n);
        double al = (double)rank / (double)n;
        double th = 2 + 2 * ((al > 0 ? al * log(1 / al) : 0) + (al < 1 ? (1 - al) * log(1 / (1 - al)) : 0));
        long long c = 0;
        for (int r = 0; r < RRUNS; r++) {
            memcpy(a, k, n * sizeof *a);
            quickselect(a, n, rank, &c);
        }
        printf("%8.3f %9zu %10.3f %8.3f\n", al, rank, (double)c / RRUNS / (double)n, th);
    }

    printf("\nrepeated keys: the median of n = 100000 keys below m (seed 65), Lomuto's partition\n"
           "against three-way; comparisons a key, mean of %d runs\n", RUNS);
    printf("%11s %10s %10s\n", "m", "lomuto", "three-way");
    n = 100000;
    rng_seed(65);
    for (long long m = 10; m <= 1LL << 31; m = m == 100000 ? 1LL << 31 : m * 10) {
        for (size_t i = 0; i < n; i++)
            k[i] = (int)rng_below((uint64_t)m);
        long long c1 = 0, c3 = 0;
        for (int r = 0; r < RUNS; r++) {
            memcpy(a, k, n * sizeof *a);
            quickselect(a, n, n / 2, &c1);
            memcpy(a, k, n * sizeof *a);
            quickselect3(a, n, n / 2, &c3);
        }
        printf("%11lld %10.2f %10.2f\n", m, (double)c1 / RUNS / (double)n, (double)c3 / RUNS / (double)n);
    }

    printf("\nthe percentiles of the response times in ../data/latencies.txt (microseconds);\n"
           "times: median of %d runs\n", RUNS);
    FILE *f = fopen("../data/latencies.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/latencies.txt\n");
        return 1;
    }
    n = 0;
    long x;
    double sum = 0;
    while (n < 10000000 && fscanf(f, "%ld", &x) == 1) {
        k[n++] = (int)x;
        sum += (double)x;
    }
    fclose(f);
    unsigned bp[] = {5000, 9000, 9900, 9990};
    int ps[4], pq[4], p4[4];
    double ts[RUNS], tf[RUNS], tp[RUNS];
    long long cf = 0, cp = 0;
    qcompares = 0;
    for (int r = 0; r < RUNS; r++) {
        double t0 = now();
        memcpy(a, k, n * sizeof *a);
        qsort(a, n, sizeof *a, cmp_int);
        for (int j = 0; j < 4; j++)
            ps[j] = a[pct_rank(bp[j], n)];
        ts[r] = now() - t0;
        t0 = now();
        for (int j = 0; j < 4; j++) {                    /* each percentile from a fresh copy */
            memcpy(a, k, n * sizeof *a);
            p4[j] = quickselect3(a, n, pct_rank(bp[j], n), &cf);
        }
        tf[r] = now() - t0;
        t0 = now();
        if (percentiles(k, n, bp, 4, pq, &cp) != 0) {
            printf("out of memory\n");
            return 1;
        }
        tp[r] = now() - t0;
    }
    if (memcmp(ps, pq, sizeof ps) != 0 || memcmp(ps, p4, sizeof ps) != 0) {
        printf("the three ways give different percentiles\n");
        return 1;
    }
    printf("%-44s %11s %8s\n", "method", "compares", "ms");
    printf("%-44s %11lld %8.2f\n", "copy, qsort, read the four ranks", qcompares / RUNS, 1e3 * median_of(ts, RUNS));
    printf("%-44s %11lld %8.2f\n", "four quickselect3, each on a fresh copy", cf / RUNS, 1e3 * median_of(tf, RUNS));
    printf("%-44s %11lld %8.2f\n", "percentiles(): one copy, from the last rank", cp / RUNS,
           1e3 * median_of(tp, RUNS));
    printf("%zu times: p50 %d, p90 %d, p99 %d, p99.9 %d\n", n, ps[0], ps[1], ps[2], ps[3]);
    printf("mean %.0f, which is %.2f times the median\n", sum / (double)n, sum / (double)n / ps[0]);

    printf("\nthe k largest of n = 1000000 random keys below 2^31 (seed 66), in decreasing order:\n"
           "top_k of Session 14 (a min-heap of k items) against quickselect3 for rank n-k and then\n"
           "qsort of the k keys above it; c: comparisons; times: median of %d runs\n", RUNS);
    printf("%8s %12s %10s %14s %13s\n", "k", "heap c", "heap ms", "select+sort c", "select+sort ms");
    n = 1000000;
    rng_seed(66);
    Item *it = cmalloc(n * sizeof *it), *out = cmalloc(100000 * sizeof *out);
    for (size_t i = 0; i < n; i++) {
        k[i] = (int)(rng_next() >> 33);
        it[i] = (Item){k[i], (long long)i};
    }
    for (size_t kk = 10; kk <= 100000; kk *= 10) {
        double th[RUNS], tsel[RUNS];
        long long ch = 0, cs = 0;
        for (int r = 0; r < RUNS; r++) {
            double t0 = now();
            top_k(it, n, kk, out, &ch);
            th[r] = now() - t0;
            memcpy(a, k, n * sizeof *a);
            qcompares = 0;
            t0 = now();
            quickselect3(a, n, n - kk, &cs);
            qsort(a + (n - kk), kk, sizeof *a, cmp_int);
            tsel[r] = now() - t0;
            cs += qcompares;
        }
        for (size_t i = 0; i < kk; i++)
            if (out[i].pri != a[n - 1 - i]) {
                printf("top_k and selection differ\n");
                return 1;
            }
        printf("%8zu %12lld %10.2f %14lld %13.2f\n", kk, ch / RUNS, 1e3 * median_of(th, RUNS), cs / RUNS,
               1e3 * median_of(tsel, RUNS));
    }
    printf("\n");                                     /* a blank line before the output of bench_mom */
    cfree(out);
    cfree(it);
    cfree(a);
    cfree(k);
    return 0;
}
