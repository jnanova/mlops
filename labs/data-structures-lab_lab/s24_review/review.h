/* review.h: four practice tasks on Units 3 to 5, each the size of a lab task
 * (Session 24). The helpers marked "given" are written in review.c; the four functions
 * marked "task" are the practice. */
#ifndef REVIEW_H
#define REVIEW_H
#include <stddef.h>

/* ---- 24A: is this tree a binary search tree? ------------------------------------ */
typedef struct TNode {
    long long key;
    struct TNode *left, *right;
} TNode;

/* given: a new node; NULL if memory ran out */
TNode *tn_new(long long key, TNode *left, TNode *right);
/* given: frees the whole tree, without recursion */
void tn_free(TNode *t);
/* given: the keys inserted in this order into an empty binary search tree, repeats
 * left out; NULL if n is 0 */
TNode *bst_of(const long long *keys, size_t n);

/* task 24.1: 1 if t is a binary search tree, else 0: for every node, every key in its
 * left subtree is smaller than its key and every key in its right subtree is larger
 * (so no key repeats). An empty tree is one. The walk may recurse: it is used on trees
 * of height at most a few thousand. */
int is_bst(const TNode *t);

/* ---- 24B: the running median with two heaps ------------------------------------- */
/* A binary heap of long long values in an array (Session 14): a min-heap, or a
 * max-heap if max is 1. All its functions are given. */
typedef struct {
    long long *a;
    size_t n, cap;
    int max;
} IHeap;

void ih_init(IHeap *h, int max);
void ih_free(IHeap *h);
int ih_reserve(IHeap *h, size_t need);  /* room for need values; -1 if out of memory */
int ih_push(IHeap *h, long long x);     /* -1 if memory ran out */
long long ih_pop(IHeap *h);             /* removes and returns the top; h not empty */
long long ih_top(const IHeap *h);       /* the smallest (if max, the largest) value */

/* The running median: two heaps that keep the median of the values added so far on
 * top of lo. Every value of lo is <= every value of hi, and lo.n == hi.n or
 * lo.n == hi.n + 1. */
typedef struct {
    IHeap lo;               /* a max-heap: the smaller half of the values */
    IHeap hi;               /* a min-heap: the larger half */
    long long moves;        /* the values moved from one heap to the other, in all */
} RunMedian;

void rm_init(RunMedian *r);                 /* given */
void rm_free(RunMedian *r);                 /* given */
/* task 24.2: adds x, keeping both rules; -1 (and nothing changed) if out of memory */
int rm_add(RunMedian *r, long long x);
/* given: the lower median, the ((n + 1) / 2)-th smallest of the n values added, which
 * is the top of lo; -1 if n is 0 */
int rm_median(const RunMedian *r, long long *m);

/* ---- 24C: merging overlapping intervals ----------------------------------------- */
typedef struct {
    int start, end;         /* the half-open interval [start, end), start < end */
} Interval;

/* given: for qsort, by start, then by end */
int iv_cmp(const void *x, const void *y);

/* task 24.3: sorts a[0..n-1] with qsort and iv_cmp, then merges, in place, every two
 * intervals that overlap or touch (one starts where the other ends), so that
 * a[0..k-1] are disjoint, in order, with a gap between each two, and cover exactly
 * the points that a[0..n-1] covered. Returns k. */
size_t merge_intervals(Interval *a, size_t n);

/* ---- 24D: the longest increasing subsequence ------------------------------------ */
/* task 24.4: the length of a longest strictly increasing subsequence of a[0..n-1],
 * found with the table L[i], the length of a longest increasing subsequence that
 * ends with a[i], and prev[i], the index before i on it (-1 if none). Ties: prev[i]
 * is the smallest j that gives the largest L[j]; the subsequence written into
 * out[0..len-1] ends at the smallest i with the largest L[i]. Returns the length
 * (0 if n is 0), or -1 if memory ran out. */
long lis(const long long *a, size_t n, long long *out);
#endif
