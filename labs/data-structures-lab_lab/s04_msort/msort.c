/* msort.c: merge sort with one buffer (Session 4). */
#include <string.h>
#include "bench.h"
#include "msort.h"

void merge(int *a, size_t lo, size_t mid, size_t hi, int *buf, MsortStats *st) {
    /* TODO 4.1: Copy the two runs into buf, then take the smaller front element back into a, one at a time */
    (void)a; (void)lo; (void)mid; (void)hi; (void)buf; (void)st;
}

static void msort_rec(int *a, size_t lo, size_t hi, int *buf, MsortStats *st, int depth) {
    /* TODO 4.2: Record the depth, stop at one element, sort both halves, merge them */
    (void)a; (void)lo; (void)hi; (void)buf; (void)st; (void)depth;
}

int msort(int *a, size_t n, MsortStats *st) {
    MsortStats local = {0, 0};
    if (st == NULL)
        st = &local;
    /* TODO 4.3: Allocate one buffer of n ints with cmalloc, sort, and free the buffer */
    (void)a; (void)n; (void)msort_rec;
    return 0;
}
