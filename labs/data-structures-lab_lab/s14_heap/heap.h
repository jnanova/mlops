/* heap.h: a binary min-heap of items in an array (Session 14). The children of a[i] are a[2i+1] and a[2i+2], its
 * parent a[(i-1)/2], and no item is smaller than its parent, so a[0] is the smallest. Items are ordered by pri, and
 * items of equal pri by val. Every function adds the comparisons of items it makes to *compares. */
#ifndef HEAP_H
#define HEAP_H
#include <stddef.h>

typedef struct {
    long long pri;
    long long val;
} Item;

int item_less(Item x, Item y, long long *compares);         /* x before y: by pri, then by val; counts 1 */

void sift_up(Item *a, size_t i, long long *compares);       /* a[0..i-1] is a heap: make a[0..i] one */
void sift_down(Item *a, size_t n, size_t i, long long *compares);   /* the subtrees of i are heaps: make i's one */
void build_heap(Item *a, size_t n, long long *compares);    /* a[0..n-1] made a heap, bottom up, in O(n) */
void heap_sort(Item *a, size_t n, long long *compares);     /* a[0..n-1] in DEcreasing order, in place */

typedef struct {
    Item *a;
    size_t n, cap;
    long long compares;
} Heap;

void heap_init(Heap *h);
void heap_free(Heap *h);
int heap_push(Heap *h, Item x);                             /* -1 if out of memory */
int heap_pop(Heap *h, Item *x);                             /* the smallest item; -1 if the heap is empty */

/* The k largest of items[0..n-1], in decreasing order, into out (room for k); returns min(k, n). It keeps a min-heap
 * of the k largest seen so far in out, so it costs O(n log k) and O(k) memory. */
size_t top_k(const Item *items, size_t n, size_t k, Item *out, long long *compares);
#endif
