/* quick.h: quicksort (Session 17). Ranges are half-open, a[lo..hi-1], as in Sessions 3 and 4 (the lectures write
 * A[p..r] with both ends included). Every function adds the comparisons of two keys that it makes to st->compares,
 * and the sorts record the deepest level of recursion in st->max_depth (the first call is level 1). Random pivots
 * come from rng_below of rng.h, so that a C program and a Python program given the same seed choose the same
 * pivots and make the same comparisons. */
#ifndef QUICK_H
#define QUICK_H
#include <stddef.h>

typedef struct {
    long long compares;
    int max_depth;
} QStats;

enum { PIVOT_LAST, PIVOT_RANDOM };

/* Lomuto's partition of a[lo..hi-1] (hi > lo) around the pivot x = a[hi-1]. Afterwards a[lo..q-1] <= x, a[q] = x and
 * a[q+1..hi-1] > x. Returns q; makes hi - lo - 1 comparisons. */
size_t lomuto(int *a, size_t lo, size_t hi, QStats *st);

/* Sorts a[0..n-1] with Lomuto's partition and recursion on both sides. The pivot of a range is its last key
 * (PIVOT_LAST), or a key chosen at random and swapped to the end first (PIVOT_RANDOM). */
void quick_sort(int *a, size_t n, int pivot, QStats *st);

/* Three-way partition of a[lo..hi-1] around the value x (the Dutch national flag). Afterwards a[lo..*lt-1] < x,
 * a[*lt..*gt-1] = x and a[*gt..hi-1] > x. One comparison for a key smaller than x, two for any other. */
void partition3(int *a, size_t lo, size_t hi, int x, size_t *lt, size_t *gt, QStats *st);

/* Sorts a[0..n-1] with a random pivot and three-way partitioning; the smaller outer part is sorted by recursion and
 * the larger one by the loop, so the depth of recursion is at most log2 n + 1. */
void quick_sort3(int *a, size_t n, QStats *st);
#endif
