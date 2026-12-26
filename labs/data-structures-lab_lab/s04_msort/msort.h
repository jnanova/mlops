/* msort.h: merge sort with one buffer (Session 4). The buffer is allocated with cmalloc (bench.h), so that the
 * memory it uses can be counted. */
#ifndef MSORT_H
#define MSORT_H
#include <stddef.h>

typedef struct {
    long long comparisons;     /* comparisons of two elements */
    int max_depth;             /* the deepest level of recursion reached (the whole array is level 1) */
} MsortStats;

/* Merges the sorted runs a[lo .. mid-1] and a[mid .. hi-1] into a[lo .. hi-1], using buf[lo .. hi-1]. */
void merge(int *a, size_t lo, size_t mid, size_t hi, int *buf, MsortStats *st);

/* Sorts a[0 .. n-1]; st may be NULL. Returns 0, or -1 if the buffer could not be allocated. */
int msort(int *a, size_t n, MsortStats *st);
#endif
