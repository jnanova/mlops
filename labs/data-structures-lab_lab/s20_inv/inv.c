/* inv.c: counting inversions by merge sort, and Kendall's tau (Session 20). */
#include "bench.h"
#include "inv.h"

long long inv_brute(const int *a, size_t n) {
    long long c = 0;
    /* TODO 20.1: Test every pair i < j and count those with a[i] > a[j] */
    (void)a; (void)n;
    return c;
}

long long merge_count(int *a, size_t lo, size_t mid, size_t hi, int *buf) {
    memcpy(buf + lo, a + lo, (hi - lo) * sizeof *a);
    size_t i = lo, j = mid, k = lo;
    long long c = 0;
    /* TODO 20.2: Merge as in Session 4; when the right run's key is taken, it is smaller than all mid - i keys left in the left run: add them */
    (void)i; (void)j; (void)k;
    return c;
}

static long long sort_count(int *a, size_t lo, size_t hi, int *buf) {
    /* TODO 20.3: One key: none. Else the inversions of each half (which sorts it) plus the split inversions of their merge */
    (void)a; (void)lo; (void)hi; (void)buf;
    return 0;
}

long long count_inversions(int *a, size_t n) {
    int *buf = cmalloc(n * sizeof *buf + 1);         /* + 1: cmalloc(0) may return NULL */
    if (buf == NULL)
        return -1;
    long long c = sort_count(a, 0, n, buf);
    cfree(buf);
    return c;
}

double kendall_tau(const int *r1, const int *r2, size_t n) {
    int *pos2 = cmalloc(n * sizeof *pos2), *seq = cmalloc(n * sizeof *seq);
    if (pos2 == NULL || seq == NULL) {
        cfree(seq);
        cfree(pos2);
        return -2;
    }
    double tau;
    /* TODO 20.4: pos2[item] = its place in ranking 2; seq = the places in ranking 2 of the items in the order of ranking 1; d = its inversions */
    (void)r1; (void)r2;
    tau = 0;
    cfree(seq);
    cfree(pos2);
    return tau;
}
