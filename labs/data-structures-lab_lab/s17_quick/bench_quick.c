/* bench_quick.c: quicksort measured (Session 17): comparisons against 2(n+1)H_n - 4n and the depth of recursion on
 * random keys, the worst case on increasing keys, and repeated keys, with merge sort (Session 4) and the qsort of
 * the C library for comparison. */
#include <math.h>
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "msort.h"
#include "quick.h"

static int *K, *A;                              /* K: the input; A: the working copy that each run sorts */
static size_t N;
static long long qcompares;                     /* the calls of cmp_int */

static int cmp_int(const void *p, const void *q) {
    int x = *(const int *)p, y = *(const int *)q;
    qcompares++;
    return (x > y) - (x < y);
}

enum { LAST, RANDOM, THREEWAY, MERGE, QSORT };
static const char *NAME[] = {"last", "random", "3way", "merge", "qsort"};

/* Sorts a copy of K (the copy is not timed) reps times with sort how; the pivots of every run come from seed 44, so
 * every run makes the same comparisons. Returns the median time in seconds; *st gets the counts of one run. */
static double run(int how, int reps, QStats *st) {
    double t[5];
    for (int r = 0; r < reps; r++) {
        memcpy(A, K, N * sizeof *A);
        rng_seed(44);
        QStats s = {0, 0};
        MsortStats m = {0, 0};
        double t0 = now();
        if (how == LAST || how == RANDOM) {
            quick_sort(A, N, how == LAST ? PIVOT_LAST : PIVOT_RANDOM, &s);
        } else if (how == THREEWAY) {
            quick_sort3(A, N, &s);
        } else if (how == MERGE) {
            msort(A, N, &m);
            s = (QStats){m.comparisons, m.max_depth};
        } else {
            qcompares = 0;
            qsort(A, N, sizeof *A, cmp_int);
            s = (QStats){qcompares, 0};
        }
        t[r] = now() - t0;
        *st = s;
        for (size_t i = 1; i < N; i++)
            if (A[i - 1] > A[i]) {
                printf("%s did not sort\n", NAME[how]);
                exit(1);
            }
    }
    qsort(t, (size_t)reps, sizeof t[0], cmp_double_);
    return t[reps / 2];
}

static void shuffled(size_t n) {                /* 0 .. n-1 in random order (Fisher-Yates, as Rng.shuffle) */
    for (size_t i = 0; i < n; i++)
        K[i] = (int)i;
    for (size_t i = n - 1; i > 0; i--) {
        size_t j = rng_below(i + 1);
        int x = K[i];
        K[i] = K[j];
        K[j] = x;
    }
}

static double expected(size_t n) {              /* 2(n+1)H_n - 4n, the mean comparisons of random quicksort */
    double h = 0;
    for (size_t k = 1; k <= n; k++)
        h += 1.0 / (double)k;
    return 2.0 * ((double)n + 1) * h - 4.0 * (double)n;
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    printf("n distinct keys in random order (seed 43). expected: 2(n+1)H_n - 4n, the mean comparisons of quicksort "
           "with a random pivot;\ndepth: the deepest level of recursion; times: median of 5 runs\n");
    printf("%9s %-7s %12s %9s %6s %7s %9s\n", "n", "sort", "compares", "/expected", "depth", "log2 n", "ns a key");
    for (N = 1000; N <= 1000000; N *= 10) {
        K = cmalloc(N * sizeof *K);
        A = cmalloc(N * sizeof *A);
        rng_seed(43);
        shuffled(N);
        for (int how = LAST; how <= QSORT; how++) {
            QStats st;
            double t = run(how, 5, &st);
            char depth[16] = "-";
            if (how != QSORT)
                snprintf(depth, sizeof depth, "%d", st.max_depth);
            printf("%9zu %-7s %12lld %9.3f %6s %7.2f %9.1f\n", N, NAME[how], st.compares,
                   (double)st.compares / expected(N), depth, log2((double)N), 1e9 * t / (double)N);
        }
        cfree(A);
        cfree(K);
    }

    printf("\nincreasing input (0 .. n-1 in order): the last key of every range is its largest; times: median of 3 "
           "runs\n");
    printf("%9s %13s %13s %7s %9s %11s %6s %9s\n", "n", "last pivot:", "compares", "depth", "ms", "random:",
           "depth", "ms");
    printf("%9s %13s %13s %7s %9s %11s\n", "", "", "", "", "", "compares");
    for (N = 1000; N <= 32000; N *= 2) {
        K = cmalloc(N * sizeof *K);
        A = cmalloc(N * sizeof *A);
        for (size_t i = 0; i < N; i++)
            K[i] = (int)i;
        QStats sl, sr;
        double tl = run(LAST, 3, &sl), tr = run(RANDOM, 3, &sr);
        printf("%9zu %13s %13lld %7d %9.2f %11lld %6d %9.3f\n", N, "", sl.compares, sl.max_depth, 1e3 * tl,
               sr.compares, sr.max_depth, 1e3 * tr);
        cfree(A);
        cfree(K);
    }

    printf("\nrepeated keys: n = 50000 keys drawn from 0 .. k-1 (seed 45); compares a key; times: median of 3 runs\n");
    printf("%7s %12s %7s %8s %12s %7s %8s %12s %8s\n", "k", "random:", "depth", "ms", "3way:", "depth", "ms",
           "qsort:", "ms");
    printf("%7s %12s %7s %8s %12s %7s %8s %12s\n", "", "compares", "", "", "compares", "", "", "compares");
    N = 50000;
    K = cmalloc(N * sizeof *K);
    A = cmalloc(N * sizeof *A);
    size_t ks[] = {1, 2, 4, 16, 256, 4096, 50000};
    rng_seed(45);
    for (int i = 0; i < 7; i++) {
        for (size_t j = 0; j < N; j++)
            K[j] = (int)rng_below(ks[i]);
        QStats sr, s3, sq;
        double tr = run(RANDOM, 3, &sr), t3 = run(THREEWAY, 3, &s3), tq = run(QSORT, 3, &sq);
        printf("%7zu %12.2f %7d %8.2f %12.2f %7d %8.2f %12.2f %8.2f\n", ks[i], (double)sr.compares / (double)N,
               sr.max_depth, 1e3 * tr, (double)s3.compares / (double)N, s3.max_depth, 1e3 * t3,
               (double)sq.compares / (double)N, 1e3 * tq);
    }
    cfree(A);
    cfree(K);
    return 0;
}
