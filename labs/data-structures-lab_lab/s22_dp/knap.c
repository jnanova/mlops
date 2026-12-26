/* knap.c: the 0/1 knapsack by a table, with the items traced back (Session 22). */
#include "bench.h"
#include "knap.h"

#define AT(i, w) K[(size_t)(i) * (size_t)(W + 1) + (size_t)(w)]

void knap_table(const int *wt, const int *v, int n, int W, long long *K) {
    for (int w = 0; w <= W; w++)
        AT(0, w) = 0;                   /* no items: no value */
    /* TODO 22.4: Row i: leave item i-1 out (the entry above), or, if it fits, take it with the best of row i-1 for the room left; keep the larger */
    (void)wt; (void)v; (void)n;
}

int knap_items(const long long *K, const int *wt, int n, int W, int *out) {
    int m = 0;
    /* TODO 22.5: From row n and w = W upwards: if the entry differs from the one above, item i-1 was taken: record it and take its weight from w */
    (void)K; (void)wt; (void)n; (void)W; (void)out;
    return m;
}

long long knap_value(const int *wt, const int *v, int n, int W) {
    long long *best = ccalloc((size_t)W + 1, sizeof *best);
    if (best == NULL)
        return -1;
    for (int i = 0; i < n; i++)
        for (int w = W; w >= wt[i]; w--)        /* downwards: best[w - wt[i]] is still the old row */
            if (best[w - wt[i]] + v[i] > best[w])
                best[w] = best[w - wt[i]] + v[i];
    long long r = best[W];
    cfree(best);
    return r;
}

long long knap_brute(const int *wt, const int *v, int n, int W) {
    long long best = 0, val = 0;
    long weight = 0;
    unsigned long in = 0;               /* the set, one bit per item, in Gray-code order */
    for (unsigned long s = 1; s < (1UL << n); s++) {
        int i = __builtin_ctzl(s);      /* the item that changes: the lowest set bit of s (a gcc builtin) */
        in ^= 1UL << i;
        if (in >> i & 1) {
            weight += wt[i];
            val += v[i];
        } else {
            weight -= wt[i];
            val -= v[i];
        }
        if (weight <= W && val > best)
            best = val;
    }
    return best;
}
