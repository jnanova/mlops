/* bench_inv.c: counting inversions measured (Session 20): testing every pair against merge sort, the input order
 * and insertion sort, and Kendall's tau of two rankings: the rankings of data/rankings.txt, and two models whose
 * scores differ by noise. */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "isort.h"
#include "inv.h"

static double median3(double t[3]) {
    qsort(t, 3, sizeof t[0], cmp_double_);
    return t[1];
}

typedef struct {
    int score, id;
} Scored;

static int cmp_scored(const void *p, const void *q) {   /* by score, then by item */
    const Scored *x = p, *y = q;
    if (x->score != y->score)
        return (x->score > y->score) - (x->score < y->score);
    return (x->id > y->id) - (x->id < y->id);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    size_t N = 10000000;
    int *k = cmalloc(N * sizeof *k), *a = cmalloc(N * sizeof *a);
    if (k == NULL || a == NULL) {
        printf("out of memory\n");
        return 1;
    }

    int probe[] = {3, 7, 1, 8, 2, 6, 5, 4};             /* the example of Lecture 30: 14 inversions */
    if (inv_brute(probe, 8) != 14 || count_inversions(probe, 8) != 14) {
        printf("inv_brute or count_inversions misses the 14 inversions of 3 7 1 8 2 6 5 4:\n"
               "write steps 20.1 to 20.3 first\n");
        return 1;
    }

    printf("the inversions of n random keys below 2^31 (seed 73), by testing every pair and by\n"
           "merge sort; ratio: inversions / (n(n-1)/4), their expected number; median of 3 runs\n");
    printf("%9s %16s %7s %11s %10s\n", "n", "inversions", "ratio", "pairs ms", "merge ms");
    rng_seed(73);
    for (size_t n = 1000; n <= N; n = n < 32000 ? 2 * n : n == 32000 ? 100000 : 10 * n) {
        for (size_t i = 0; i < n; i++)
            k[i] = (int)(rng_next() >> 33);
        double tb[3] = {0, 0, 0}, tm[3];
        long long ib = -1, im = 0;
        for (int r = 0; r < 3; r++) {
            if (n <= 32000) {
                double t0 = now();
                ib = inv_brute(k, n);
                tb[r] = now() - t0;
            }
            memcpy(a, k, n * sizeof *a);
            double t0 = now();
            im = count_inversions(a, n);
            tm[r] = now() - t0;
        }
        if (im < 0 || (n <= 32000 && ib != im)) {
            printf("the two counts differ\n");
            return 1;
        }
        double ratio = (double)im / ((double)n * (double)(n - 1) / 4);
        if (n <= 32000)
            printf("%9zu %16lld %7.4f %11.2f %10.3f\n", n, im, ratio, 1e3 * median3(tb), 1e3 * median3(tm));
        else
            printf("%9zu %16lld %7.4f %11s %10.3f\n", n, im, ratio, "-", 1e3 * median3(tm));
    }

    size_t n = 1000000;
    printf("\nthe order of the input, n = %zu (seed 75): merge sort takes O(n log n) in any\n"
           "order; insertion sort (Session 2) shifts a key once for each inversion, and is not run\n"
           "where that would take hours; times: merge sort, median of 3 runs; insertion sort, 1 run\n", n);
    printf("%-22s %16s %10s %12s\n", "input", "inversions", "merge ms", "insertion ms");
    rng_seed(75);
    const char *kinds[] = {"increasing", "nearly sorted", "the smallest key last", "random", "decreasing"};
    for (int kind = 0; kind < 5; kind++) {
        for (size_t i = 0; i < n; i++)
            k[i] = kind == 2 ? (int)((i + 1) % n) : kind == 3 ? (int)(rng_next() >> 33)
                 : kind == 4 ? (int)(n - 1 - i) : (int)i;
        if (kind == 1)
            for (size_t s = 0; s < n / 100; s++) {      /* swap 1% of the keys with their right neighbour */
                size_t i = rng_below(n - 1);
                int t = k[i];
                k[i] = k[i + 1];
                k[i + 1] = t;
            }
        double tm[3];
        long long im = 0;
        for (int r = 0; r < 3; r++) {
            memcpy(a, k, n * sizeof *a);
            double t0 = now();
            im = count_inversions(a, n);
            tm[r] = now() - t0;
        }
        if (im <= 100000000) {
            memcpy(a, k, n * sizeof *a);
            Counts ct = {0, 0};
            double t0 = now();
            isort(a, n, &ct);
            double ti = now() - t0;
            if (ct.moves - (long long)(n - 1) != im) {
                printf("insertion sort's shifts differ from the inversions\n");
                return 1;
            }
            printf("%-22s %16lld %10.2f %12.2f\n", kinds[kind], im, 1e3 * median3(tm), 1e3 * ti);
        } else {
            printf("%-22s %16lld %10.2f %12s\n", kinds[kind], im, 1e3 * median3(tm), "-");
        }
    }

    printf("\nthe two rankings of ../data/rankings.txt\n");
    FILE *f = fopen("../data/rankings.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/rankings.txt\n");
        return 1;
    }
    int *r1 = cmalloc(1000 * sizeof *r1), *r2 = cmalloc(1000 * sizeof *r2);
    size_t m = 0, m2 = 0;
    int id;
    char c;
    while (m < 1000 && fscanf(f, " it%d%c", &id, &c) == 2) {     /* the first line: it000 .. it199 in A's order */
        r1[m++] = id;
        if (c == '\n')
            break;
    }
    while (m2 < 1000 && fscanf(f, " it%d", &id) == 1)
        r2[m2++] = id;
    fclose(f);
    if (m != m2 || m < 2) {
        printf("the two lines of ../data/rankings.txt differ in length\n");
        return 1;
    }
    double tau = kendall_tau(r1, r2, m);
    printf("%zu items, %.0f of the %zu pairs ordered differently, Kendall's tau %.4f\n", m,
           (1 - tau) * (double)m * (double)(m - 1) / 4, m * (m - 1) / 2, tau);

    n = 100000;
    printf("\ntwo models score n = %zu items: A gives item i the score i, B adds a noise from 0\n"
           "to w-1 (seed 76); Kendall's tau of their rankings, and its expected value\n", n);
    printf("%9s %10s %10s %10s\n", "w", "w/n", "tau", "expected");
    Scored *sc = cmalloc(n * sizeof *sc);
    for (size_t i = 0; i < n; i++)
        a[i] = (int)i;                                   /* a: ranking A, the items in the order 0 .. n-1 */
    rng_seed(76);
    for (long long w = 1; w <= 10000000; w *= 10) {
        for (size_t i = 0; i < n; i++)
            sc[i] = (Scored){(int)i + (int)rng_below((uint64_t)w), (int)i};
        qsort(sc, n, sizeof *sc, cmp_scored);
        for (size_t i = 0; i < n; i++)
            k[i] = sc[i].id;                             /* k: ranking B */
        double t = kendall_tau(a, k, n);
        double e = 0;                                    /* expected pairs at distance d that swap: X_i - X_j > d */
        for (long long d = 1; d < (long long)n && d <= w - 2; d++)
            e += (double)((long long)n - d) * (double)(w - d) * (double)(w - d - 1) / (2.0 * (double)w * (double)w);
        printf("%9lld %10.4f %10.4f %10.4f\n", w, (double)w / (double)n, t,
               1 - 4 * e / ((double)n * (double)(n - 1)));
    }
    cfree(sc);
    cfree(r2);
    cfree(r1);
    cfree(a);
    cfree(k);
    return 0;
}
