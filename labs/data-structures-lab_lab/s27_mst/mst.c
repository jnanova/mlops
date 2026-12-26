/* mst.c: minimum spanning trees (Session 27): Kruskal's algorithm with the disjoint sets of Session 16, and Prim's
 * algorithm with the heap of Session 14. */
#include <stdlib.h>
#include "bench.h"
#include "dsu.h"
#include "heap.h"
#include "mst.h"

static int item_cmp(const void *a, const void *b) {    /* by pri, then by val, as item_less in heap.c */
    const Item *x = a, *y = b;
    if (x->pri != y->pri)
        return x->pri < y->pri ? -1 : 1;
    return (x->val > y->val) - (x->val < y->val);
}

long kruskal(size_t n, size_t m, const int *eu, const int *ev, const int *ew, size_t trees, int *tree,
             long long *total) {
    Item *e = cmalloc((m > 0 ? m : 1) * sizeof *e);
    DSU d;
    if (e == NULL || dsu_init(&d, n, 1, 1) != 0) {
        cfree(e);
        return -1;
    }
    for (size_t k = 0; k < m; k++)
        e[k] = (Item){ew[k], (long long)k};
    qsort(e, m, sizeof *e, item_cmp);       /* the edges by weight, equal weights by number */
    long kept = 0;
    *total = 0;
    /* TODO 27.1: Take the edges in this order, and keep each edge whose ends are in two different sets, joining the sets, until only `trees` sets are left */
    (void)eu; (void)ev; (void)trees; (void)tree;
    dsu_free(&d);
    cfree(e);
    return kept;
}

long prim(const Graph *g, int s, int *parent, int *key, long long *total) {
    unsigned char *in = ccalloc(g->n > 0 ? g->n : 1, 1);       /* in[v]: v is in the tree */
    for (size_t v = 0; v < g->n; v++) {
        parent[v] = -1;
        key[v] = 0;
    }
    Heap h;
    heap_init(&h);
    *total = 0;
    long size = 0;
    int ok = in != NULL && heap_push(&h, (Item){0, s}) == 0;    /* ok: no push has run out of memory */
    /* TODO 27.2: Pop the lightest item; pass it over if its vertex is in the tree; else add the vertex, and push each neighbour outside the tree with a first or a lighter edge to it */
    (void)g;
    heap_free(&h);
    cfree(in);
    return ok ? size : -1;
}
