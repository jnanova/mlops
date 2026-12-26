/* mom.h: the median of medians, selection in worst-case linear time (Session 19, an extension). Comparisons are
 * counted as in qselect.h: one for each test of two keys. */
#ifndef MOM_H
#define MOM_H
#include <stddef.h>

/* The key of rank k (lo <= k < hi) within a[lo..hi-1], whose keys are rearranged. No random numbers: the pivot is
 * the median of the medians of groups of five, which guarantees O(n) comparisons for every input. */
int mom_select(int *a, size_t lo, size_t hi, size_t k, long long *compares);
#endif
