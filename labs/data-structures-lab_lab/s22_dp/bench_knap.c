/* bench_knap.c: the 0/1 knapsack measured (Session 22): the items of data/items.txt by the table, by the search of
 * all sets and by a greedy rule; and the time of the table as the weights are written in smaller units, which makes
 * the same problem a larger table. */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "knap.h"

#define MAXN 64

static int order_n, *order_wt, *order_v;
static int by_ratio(const void *x, const void *y) {         /* decreasing value per unit of weight, then index */
    int a = *(const int *)x, b = *(const int *)y;
    long long l = (long long)order_v[a] * order_wt[b], r = (long long)order_v[b] * order_wt[a];
    if (l != r)
        return (l < r) - (l > r);
    return (a > b) - (a < b);
}

/* the greedy rule of Lecture 31 for whole items: the best value per kilogram first, each item that still fits */
static long long greedy(const int *wt, const int *v, int n, int W) {
    int idx[MAXN];
    for (int i = 0; i < n; i++)
        idx[i] = i;
    order_n = n;
    order_wt = (int *)wt;
    order_v = (int *)v;
    qsort(idx, (size_t)n, sizeof idx[0], by_ratio);
    long long val = 0;
    for (int i = 0; i < n; i++)
        if (wt[idx[i]] <= W) {
            W -= wt[idx[i]];
            val += v[idx[i]];
        }
    return val;
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    int w1[] = {1, 3, 4, 5}, v1[] = {1, 4, 5, 7}, o1[4];
    long long K1[5 * 8];
    knap_table(w1, v1, 4, 7, K1);
    if (K1[4 * 8 + 7] != 9 || knap_items(K1, w1, 4, 7, o1) != 2) {
        printf("the four items of Lecture 35 do not give 9 with two items: write steps 22.4 and 22.5 first\n");
        return 1;
    }

    FILE *f = fopen("../data/items.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/items.txt\n");
        return 1;
    }
    int W, n = 0, wt[MAXN], v[MAXN], id[MAXN];
    if (fscanf(f, "%d", &W) != 1)
        return 1;
    while (n < MAXN && fscanf(f, " i%d %d %d", &id[n], &wt[n], &v[n]) == 3)
        n++;
    fclose(f);
    long long *K = cmalloc((size_t)(n + 1) * (size_t)(W + 1) * sizeof *K);
    int out[MAXN];
    double t0 = now();
    knap_table(wt, v, n, W, K);
    double tt = now() - t0;
    long long best = K[(size_t)n * (size_t)(W + 1) + (size_t)W];
    int m = knap_items(K, wt, n, W, out), sw = 0;
    printf("../data/items.txt: %d items, capacity %d\n", n, W);
    printf("the table (%d x %d entries, %.3f ms): value %lld with the items\n ", n + 1, W + 1, 1e3 * tt, best);
    for (int i = m - 1; i >= 0; i--) {
        printf(" i%02d", id[out[i]]);
        sw += wt[out[i]];
    }
    printf("\n  of weight %d\n", sw);
    t0 = now();
    long long bb = knap_brute(wt, v, n, W);
    printf("the search of all %ld sets: value %lld (%.1f ms)\n", 1L << n, bb, 1e3 * (now() - t0));
    printf("greedy by value per unit of weight: value %lld\n", greedy(wt, v, n, W));
    cfree(K);

    int all = 0;                                /* the weight of all the items */
    for (int i = 0; i < n; i++)
        all += wt[i];
    K = cmalloc((size_t)(n + 1) * (size_t)(all + 1) * sizeof *K);
    knap_table(wt, v, n, all, K);
    int short_by = 0, worst_c = 0;
    long long worst = 0;
    for (int c = 1; c <= all; c++) {            /* row n holds the best value for every capacity c <= all */
        long long b = K[(size_t)n * (size_t)(all + 1) + (size_t)c], g = greedy(wt, v, n, c);
        if (g < b) {
            short_by++;
            if (b - g > worst) {
                worst = b - g;
                worst_c = c;
            }
        }
    }
    long long bw = K[(size_t)n * (size_t)(all + 1) + (size_t)worst_c];
    printf("every capacity from 1 to %d, from the last row of one table: greedy falls short\n"
           "for %d of them, most at capacity %d (%lld against %lld, %.1f%% less)\n", all, short_by, worst_c,
           bw - worst, bw, 100.0 * (double)worst / (double)bw);
    cfree(K);

    printf("\nthe same items with the weights and the capacity in units s times smaller: the\n"
           "best value in one row of W + 1 entries; the full table would need (n+1)(W+1) entries\n");
    printf("%8s %10s %8s %12s %12s %13s\n", "s", "W", "value", "one row ms", "row MB", "table MB");
    int ws[MAXN];
    for (long s = 1; s <= 100000; s *= 10) {
        for (int i = 0; i < n; i++)
            ws[i] = wt[i] * (int)s;
        int Ws = W * (int)s;
        t0 = now();
        long long val = knap_value(ws, v, n, Ws);
        double t = now() - t0;
        printf("%8ld %10d %8lld %12.3f %12.2f %13.2f\n", s, Ws, val, 1e3 * t, 8.0 * (Ws + 1) / 1e6,
               8.0 * (n + 1) * (Ws + 1.0) / 1e6);
    }
    printf("\n");
    return 0;
}
