/* qselect.h: selection without sorting (Session 19). The key of rank k of n keys is the key that would be at index
 * k if they were sorted (rank 0 is the smallest). Every function adds the comparisons of two keys it makes to
 * *compares. Random pivots come from rng_below of rng.h, as in Session 17. */
#ifndef QSELECT_H
#define QSELECT_H
#include <stddef.h>

/* The key of rank k (lo <= k < hi), found by quickselect within a[lo..hi-1]. The keys of a[lo..hi-1] are
 * rearranged: afterwards a[lo..k-1] <= a[k] <= a[k+1..hi-1]. */
int select_range(int *a, size_t lo, size_t hi, size_t k, long long *compares);
/* select_range(a, 0, n, k, compares) */
int quickselect(int *a, size_t n, size_t k, long long *compares);

/* The same with three-way partitioning (Session 17) around a random key: the keys
 * equal to the pivot are done at once, so equal keys cost no more than distinct ones. */
int select3_range(int *a, size_t lo, size_t hi, size_t k, long long *compares);
/* select3_range(a, 0, n, k, compares) */
int quickselect3(int *a, size_t n, size_t k, long long *compares);

/* The rank of a percentile given in hundredths of a per cent (bp: 5000 is the 50th percentile, 9990 the 99.9th),
 * by the nearest-rank rule: the smallest rank r such that at least bp/10000 of the n keys have rank <= r, that is
 * ceil(bp n / 10000) - 1, and 0 for bp = 0. Integer arithmetic only, so that no rounding can move a rank. */
size_t pct_rank(unsigned bp, size_t n);

/* The percentiles bp[0] < bp[1] < ... < bp[m-1] of x[0..n-1] (n >= 1) into out[0..m-1], from a copy of x, which is
 * left unchanged, by select3_range; each selection starts where the one before ended. Returns 0, or -1 if memory
 * ran out. */
int percentiles(const int *x, size_t n, const unsigned *bp, size_t m, int *out, long long *compares);
#endif
