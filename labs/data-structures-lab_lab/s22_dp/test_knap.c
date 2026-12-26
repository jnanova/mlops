/* test_knap.c: tests of knap.c (Session 22). The random tests use the same seeds as test_knap.py and must find the
 * same totals. */
#include <stdio.h>
#include "bench.h"
#include "knap.h"
#include "labtest.h"
#include "rng.h"

static long long K[13 * 41];

/* 1 if the items out[0..m-1] are in decreasing order, weigh at most W and are worth value */
static int valid(const int *wt, const int *v, const int *out, int m, int W, long long value) {
    long long sw = 0, sv = 0;
    for (int i = 0; i < m; i++) {
        if (i > 0 && out[i] >= out[i - 1])
            return 0;
        sw += wt[out[i]];
        sv += v[out[i]];
    }
    return sw <= W && sv == value;
}

int main(void) {
    int out[16];

    /* the four items of Lecture 35 (weights 1, 3, 4, 5, values 1, 4, 5, 7) and a capacity of 7: the best value is 9,
       with the items of weights 3 and 4 */
    int w1[] = {1, 3, 4, 5}, v1[] = {1, 4, 5, 7};
    knap_table(w1, v1, 4, 7, K);
    CHECK_INT(K[4 * 8 + 7], 9);
    CHECK_INT(K[1 * 8 + 7], 1);
    CHECK_INT(knap_items(K, w1, 4, 7, out), 2);
    CHECK(out[0] == 2 && out[1] == 1);
    CHECK_INT(knap_value(w1, v1, 4, 7), 9);

    /* the items of CLRS (10 kg worth 60, 20 kg worth 100, 30 kg worth 120): 180 for 40 kg, with the first and third;
       220 for 50 kg, with the second and third */
    int w2[] = {10, 20, 30}, v2[] = {60, 100, 120};
    knap_table(w2, v2, 3, 40, K);
    CHECK_INT(K[3 * 41 + 40], 180);
    CHECK_INT(knap_value(w2, v2, 3, 50), 220);
    CHECK_INT(knap_brute(w2, v2, 3, 50), 220);

    /* a capacity of 0; an item heavier than the knapsack; no items */
    knap_table(w1, v1, 4, 0, K);
    CHECK_INT(K[4], 0);
    CHECK_INT(knap_items(K, w1, 4, 0, out), 0);
    int w3[] = {9}, v3[] = {100};
    knap_table(w3, v3, 1, 8, K);
    CHECK_INT(K[1 * 9 + 8], 0);
    knap_table(w3, v3, 0, 8, K);
    CHECK_INT(K[8], 0);

    /* 200 random sets of 1 to 12 items (seed 86) with capacities up to 40: the table, the one row and the search of
       all sets agree, and the items traced back are a best set */
    rng_seed(86);
    int wt[12], v[12], bad = 0;
    long long total = 0;
    for (int t = 0; t < 200; t++) {
        int n = 1 + (int)rng_below(12), W = (int)rng_below(41);
        for (int i = 0; i < n; i++) {
            wt[i] = 1 + (int)rng_below(15);
            v[i] = (int)rng_below(50);
        }
        knap_table(wt, v, n, W, K);
        long long best = K[(size_t)n * (size_t)(W + 1) + (size_t)W];
        int m = knap_items(K, wt, n, W, out);
        if (best != knap_brute(wt, v, n, W) || best != knap_value(wt, v, n, W) || !valid(wt, v, out, m, W, best))
            bad++;
        total += best + m;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 18503);
    CHECK_INT(heap_now, 0);
    return report("test_knap");
}
