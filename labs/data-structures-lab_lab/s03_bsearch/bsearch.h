/* bsearch.h: binary search in a sorted array (Session 3). a[0 .. n-1] is sorted in increasing order and may hold
 * equal elements. The searches add the number of times their loop runs to bs_probes. */
#ifndef BSEARCH_H
#define BSEARCH_H
#include <stddef.h>

extern long long bs_probes;

size_t lower_bound(const int *a, size_t n, int x);     /* the first i with a[i] >= x; n if there is none */
size_t upper_bound(const int *a, size_t n, int x);     /* the first i with a[i] > x; n if there is none */
size_t count_equal(const int *a, size_t n, int x);     /* how many elements equal x */
int contains(const int *a, size_t n, int x);           /* 1 if some element equals x, else 0 */
size_t linear_lower(const int *a, size_t n, int x);    /* lower_bound by scanning from the left */
#endif
