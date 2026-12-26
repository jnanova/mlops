/* fast.h: Kruskal's algorithm made faster where the profile points (Session 28): the
 * edges are put in order by the counting sort of Session 18 (lsort.h), since their
 * weights are small whole numbers, instead of by qsort. */
#ifndef FAST_H
#define FAST_H
#include <stddef.h>

/* step 28.1: as kruskal of Session 27 with trees = 1, for weights 0 .. maxw. The
 * records (ew[k], k) are sorted by counting_sort, which is stable, so equal weights
 * keep the order of k and the same edges are kept, in the same order, as by kruskal.
 * Returns the number of edges kept, or -1 if a weight is outside 0 .. maxw or memory
 * ran out. */
long kruskal_counting(size_t n, size_t m, const int *eu, const int *ev, const int *ew,
                      int maxw, int *tree, long long *total);
#endif
