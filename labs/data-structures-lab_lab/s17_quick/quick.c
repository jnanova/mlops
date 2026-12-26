/* quick.c: quicksort with Lomuto's partition, a random pivot and three-way partitioning (Session 17). */
#include "rng.h"
#include "quick.h"

static void swap(int *a, size_t i, size_t j) {
    int t = a[i];
    a[i] = a[j];
    a[j] = t;
}

size_t lomuto(int *a, size_t lo, size_t hi, QStats *st) {
    int x = a[hi - 1];
    size_t i = lo;                       /* a[lo..i-1] <= x and a[i..j-1] > x: the invariant of the loop */
    /* TODO 17.1: For j from lo to hi-2: if a[j] <= x (one comparison), swap it to a[i] and move i on; then put the pivot at i */
    (void)a; (void)x; (void)st; (void)swap;
    return i;
}

static void qs_rec(int *a, size_t lo, size_t hi, int pivot, QStats *st, int depth) {
    /* TODO 17.2: Record the depth; stop below two keys; swap a random pivot to the end if asked; partition; sort both sides */
    (void)a; (void)lo; (void)hi; (void)pivot; (void)st; (void)depth;
}

void quick_sort(int *a, size_t n, int pivot, QStats *st) {
    qs_rec(a, 0, n, pivot, st, 1);
}

void partition3(int *a, size_t lo, size_t hi, int x, size_t *lt, size_t *gt, QStats *st) {
    size_t l = lo, i = lo, g = hi;       /* a[lo..l-1] < x, a[l..i-1] = x, a[i..g-1] not seen yet, a[g..hi-1] > x */
    /* TODO 17.3: While i < g: a smaller key swaps to a[l]; a larger one swaps with a[g-1]; an equal one stays */
    (void)a; (void)x; (void)st; (void)i;
    *lt = l;
    *gt = g;
}

static void qs3_rec(int *a, size_t lo, size_t hi, QStats *st, int depth) {
    if (depth > st->max_depth)
        st->max_depth = depth;
    /* TODO 17.4: While two or more keys are left: a random x, partition3, the smaller part by recursion, the larger by the loop */
    (void)a; (void)lo; (void)hi; (void)st;
}

void quick_sort3(int *a, size_t n, QStats *st) {
    qs3_rec(a, 0, n, st, 1);
}
