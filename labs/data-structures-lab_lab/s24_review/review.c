/* review.c: four practice tasks on Units 3 to 5 (Session 24): checking that a tree is a binary search tree, the
 * running median with two heaps, merging overlapping intervals, and the longest increasing subsequence. */
#include <stdlib.h>
#include "bench.h"
#include "review.h"

/* ---- 24A: is this tree a binary search tree? ------------------------------------------------------------------ */
TNode *tn_new(long long key, TNode *left, TNode *right) {
    TNode *t = cmalloc(sizeof *t);
    if (t != NULL)
        *t = (TNode){key, left, right};
    return t;
}

void tn_free(TNode *t) {
    while (t != NULL) {                         /* rotate left children up until t has none, then free t */
        if (t->left != NULL) {
            TNode *l = t->left;
            t->left = l->right;
            l->right = t;
            t = l;
        } else {
            TNode *r = t->right;
            cfree(t);
            t = r;
        }
    }
}

TNode *bst_of(const long long *keys, size_t n) {
    TNode *root = NULL;
    for (size_t i = 0; i < n; i++) {
        TNode **link = &root;
        while (*link != NULL && (*link)->key != keys[i])
            link = keys[i] < (*link)->key ? &(*link)->left : &(*link)->right;
        if (*link == NULL && (*link = tn_new(keys[i], NULL, NULL)) == NULL) {
            tn_free(root);
            return NULL;
        }
    }
    return root;
}

/* TODO 24.1: Pass down the open interval (lo, hi) that the keys of a subtree must lie in; NULL means no bound */
int is_bst(const TNode *t) {
    (void)t;
    return -1;
}

/* ---- 24B: the running median with two heaps ------------------------------------------------------------------- */
void ih_init(IHeap *h, int max) {
    *h = (IHeap){NULL, 0, 0, max};
}

void ih_free(IHeap *h) {
    cfree(h->a);
    ih_init(h, h->max);
}

int ih_reserve(IHeap *h, size_t need) {
    if (need <= h->cap)
        return 0;
    size_t cap = h->cap ? h->cap : 16;
    while (cap < need)
        cap *= 2;
    long long *p = crealloc(h->a, cap * sizeof *p);
    if (p == NULL)
        return -1;
    h->a = p;
    h->cap = cap;
    return 0;
}

static int before(const IHeap *h, long long x, long long y) {     /* x belongs above y */
    return h->max ? x > y : x < y;
}

int ih_push(IHeap *h, long long x) {
    if (ih_reserve(h, h->n + 1) != 0)
        return -1;
    size_t i = h->n++;
    while (i > 0 && before(h, x, h->a[(i - 1) / 2])) {       /* sift up: move parents down until x fits */
        h->a[i] = h->a[(i - 1) / 2];
        i = (i - 1) / 2;
    }
    h->a[i] = x;
    return 0;
}

long long ih_pop(IHeap *h) {
    long long top = h->a[0], x = h->a[--h->n];
    size_t i = 0;
    for (;;) {                                  /* sift x down from the root */
        size_t c = 2 * i + 1;
        if (c >= h->n)
            break;
        if (c + 1 < h->n && before(h, h->a[c + 1], h->a[c]))
            c++;
        if (!before(h, h->a[c], x))
            break;
        h->a[i] = h->a[c];
        i = c;
    }
    if (h->n > 0)
        h->a[i] = x;
    return top;
}

long long ih_top(const IHeap *h) {
    return h->a[0];
}

void rm_init(RunMedian *r) {
    ih_init(&r->lo, 1);
    ih_init(&r->hi, 0);
    r->moves = 0;
}

void rm_free(RunMedian *r) {
    ih_free(&r->lo);
    ih_free(&r->hi);
    rm_init(r);
}

int rm_add(RunMedian *r, long long x) {
    /* TODO 24.2: Make room in both heaps; push x on lo if it is not above the top of lo, else on hi; move one top across if the sizes break the rule */
    (void)r; (void)x;
    return -1;
}

int rm_median(const RunMedian *r, long long *m) {
    if (r->lo.n == 0)
        return -1;
    *m = ih_top(&r->lo);
    return 0;
}

/* ---- 24C: merging overlapping intervals ----------------------------------------------------------------------- */
int iv_cmp(const void *x, const void *y) {
    const Interval *a = x, *b = y;
    if (a->start != b->start)
        return (a->start > b->start) - (a->start < b->start);
    return (a->end > b->end) - (a->end < b->end);
}

size_t merge_intervals(Interval *a, size_t n) {
    /* TODO 24.3: Sort by start; then extend the last merged interval while the next one starts at or before its end */
    (void)a; (void)n;
    return 0;
}

/* ---- 24D: the longest increasing subsequence ------------------------------------------------------------------ */
long lis(const long long *a, size_t n, long long *out) {
    /* TODO 24.4: Fill L and prev from left to right, each L[i] from every j < i with a[j] < a[i]; then follow prev back from the best end */
    (void)a; (void)n; (void)out;
    return -1;
}
