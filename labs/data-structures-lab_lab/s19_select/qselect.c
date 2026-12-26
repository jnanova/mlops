/* qselect.c: quickselect and percentiles without sorting (Session 19). */
#include "bench.h"
#include "rng.h"
#include "qselect.h"

static void swap(int *a, size_t i, size_t j) {
    int t = a[i];
    a[i] = a[j];
    a[j] = t;
}

/* Lomuto's partition of a[lo..hi-1] (hi > lo) around a key chosen at random, as in Session 17: afterwards
 * a[lo..q-1] <= a[q] < a[q+1..hi-1]. Returns q. */
static size_t partition(int *a, size_t lo, size_t hi, long long *compares) {
    swap(a, lo + rng_below(hi - lo), hi - 1);
    int x = a[hi - 1];
    size_t i = lo;
    for (size_t j = lo; j < hi - 1; j++) {
        (*compares)++;
        if (a[j] <= x) {
            swap(a, i, j);
            i++;
        }
    }
    swap(a, i, hi - 1);
    return i;
}

/* Three-way partition of a[lo..hi-1] around the value x, as partition3 of Session 17: a[lo..*lt-1] < x,
 * a[*lt..*gt-1] = x and a[*gt..hi-1] > x. */
static void partition3(int *a, size_t lo, size_t hi, int x, size_t *lt, size_t *gt, long long *compares) {
    size_t l = lo, i = lo, g = hi;
    while (i < g) {
        (*compares)++;
        if (a[i] < x) {
            swap(a, l++, i++);
        } else {
            (*compares)++;
            if (a[i] > x)
                swap(a, i, --g);
            else
                i++;
        }
    }
    *lt = l;
    *gt = g;
}

int select_range(int *a, size_t lo, size_t hi, size_t k, long long *compares) {
    /* TODO 19.1: While a[lo..hi-1] has two or more keys: partition it; return a[k] if the pivot landed at k; else keep the side that holds k */
    (void)lo; (void)hi; (void)compares; (void)partition;
    return a[k];                         /* one key is left, and it is at index k */
}

int quickselect(int *a, size_t n, size_t k, long long *compares) {
    return select_range(a, 0, n, k, compares);
}

int select3_range(int *a, size_t lo, size_t hi, size_t k, long long *compares) {
    /* TODO 19.2: While two or more keys are left: x = a random key of the range; partition3 around x; return x if lt <= k < gt; else keep the part that holds k */
    (void)lo; (void)hi; (void)compares; (void)partition3;
    return a[k];
}

int quickselect3(int *a, size_t n, size_t k, long long *compares) {
    return select3_range(a, 0, n, k, compares);
}

size_t pct_rank(unsigned bp, size_t n) {
    size_t r = ((size_t)bp * n + 9999) / 10000;     /* ceil(bp n / 10000) */
    return r == 0 ? 0 : r - 1;
}

int percentiles(const int *x, size_t n, const unsigned *bp, size_t m, int *out, long long *compares) {
    int *w = cmalloc(n * sizeof *w);
    if (w == NULL)
        return -1;
    memcpy(w, x, n * sizeof *w);
    size_t lo = 0;
    /* TODO 19.3: For each percentile in turn: k = its rank; select it in w[lo..n-1]; the next search can start at lo = k */
    (void)bp; (void)m; (void)out; (void)compares; (void)lo;
    cfree(w);
    return 0;
}
