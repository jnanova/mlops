/* heap.c: a binary min-heap in an array, building a heap in linear time, heapsort and top-k (Session 14). */
#include "bench.h"
#include "heap.h"

int item_less(Item x, Item y, long long *compares) {
    (*compares)++;
    return x.pri < y.pri || (x.pri == y.pri && x.val < y.val);
}

static void swap(Item *a, size_t i, size_t j) {
    Item t = a[i];
    a[i] = a[j];
    a[j] = t;
}

void sift_up(Item *a, size_t i, long long *compares) {
    /* TODO 14.1: While a[i] is smaller than its parent a[(i-1)/2], swap them and go up */
    (void)a; (void)i; (void)compares; (void)swap;
}

void sift_down(Item *a, size_t n, size_t i, long long *compares) {
    /* TODO 14.2: Find the smaller child (one comparison); if it is smaller than a[i] (a second), swap and go down */
    (void)a; (void)n; (void)i; (void)compares;
}

void build_heap(Item *a, size_t n, long long *compares) {
    /* TODO 14.3: Sift down every node that has a child, from the last one, n/2 - 1, back to the root */
    (void)a; (void)n; (void)compares;
}

void heap_sort(Item *a, size_t n, long long *compares) {
    /* TODO 14.4: Build a heap; then n-1 times swap the smallest, a[0], to the end of the heap, shrink it and sift down */
    (void)a; (void)n; (void)compares;
}

void heap_init(Heap *h) {
    *h = (Heap){NULL, 0, 0, 0};
}

void heap_free(Heap *h) {
    cfree(h->a);
    heap_init(h);
}

int heap_push(Heap *h, Item x) {
    if (h->n == h->cap) {
        size_t cap = h->cap ? 2 * h->cap : 16;
        Item *p = crealloc(h->a, cap * sizeof *p);
        if (p == NULL)
            return -1;
        h->a = p;
        h->cap = cap;
    }
    h->a[h->n] = x;
    sift_up(h->a, h->n++, &h->compares);
    return 0;
}

int heap_pop(Heap *h, Item *x) {
    if (h->n == 0)
        return -1;
    *x = h->a[0];
    h->a[0] = h->a[--h->n];
    sift_down(h->a, h->n, 0, &h->compares);
    return 0;
}

size_t top_k(const Item *items, size_t n, size_t k, Item *out, long long *compares) {
    size_t m = 0;                               /* out[0..m-1] is a min-heap of the largest items seen so far */
    /* TODO 14.5: Fill the heap with the first k items; after that, an item larger than the root replaces it and sifts down. Finally sort the heap */
    (void)items; (void)n; (void)k; (void)out; (void)compares;
    return m;
}
