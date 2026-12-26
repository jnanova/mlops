/* inv.h: counting inversions (Session 20). An inversion of a[0..n-1] is a pair of indexes i < j with a[i] > a[j];
 * equal keys are not an inversion. A sorted array has none and a decreasing one n(n-1)/2. Counts are long long:
 * a million keys can have 5 * 10^11 inversions. */
#ifndef INV_H
#define INV_H
#include <stddef.h>

/* The inversions of a[0..n-1] by testing every pair: O(n^2). */
long long inv_brute(const int *a, size_t n);

/* Merges the sorted runs a[lo..mid-1] and a[mid..hi-1] into a[lo..hi-1] with
 * buf[lo..hi-1], as merge of Session 4. Returns the split inversions: pairs with
 * one key in each run, the left one larger. */
long long merge_count(int *a, size_t lo, size_t mid, size_t hi, int *buf);

/* The inversions of a[0..n-1] by merge sort, O(n log n); a is sorted on return.
 * -1 if memory ran out. */
long long count_inversions(int *a, size_t n);

/* Kendall's tau of two rankings of the items 0..n-1 (n >= 2): r1[p] is the item at
 * place p of the first ranking, r2[p] of the second. tau = 1 - 4 d / (n (n-1)),
 * where d is the number of pairs that the two order differently: 1 for the same
 * order, -1 for opposite orders. Returns -2 if memory ran out. */
double kendall_tau(const int *r1, const int *r2, size_t n);
#endif
