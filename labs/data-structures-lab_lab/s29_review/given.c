/* given.c: the helpers of Session 29 (given.h): a heap of items and a graph in compressed arrays. */
#include <string.h>
#include "bench.h"
#include "given.h"

static int less(PItem x, PItem y) {
    return x.pri < y.pri || (x.pri == y.pri && x.val < y.val);
}

void pq_init(PQ *q) {
    *q = (PQ){NULL, 0, 0};
}

void pq_free(PQ *q) {
    cfree(q->a);
    pq_init(q);
}

int pq_push(PQ *q, long long pri, int val) {
    if (q->n == q->cap) {
        size_t cap = q->cap ? 2 * q->cap : 16;
        PItem *a = crealloc(q->a, cap * sizeof *a);
        if (a == NULL)
            return -1;
        q->a = a;
        q->cap = cap;
    }
    size_t i = q->n++;
    PItem x = {pri, val};
    while (i > 0 && less(x, q->a[(i - 1) / 2])) {   /* sift up: move the parents down */
        q->a[i] = q->a[(i - 1) / 2];
        i = (i - 1) / 2;
    }
    q->a[i] = x;
    return 0;
}

PItem pq_pop(PQ *q) {
    PItem top = q->a[0], x = q->a[--q->n];
    size_t i = 0;
    for (;;) {                                      /* sift down: move the smaller child up */
        size_t c = 2 * i + 1;
        if (c >= q->n)
            break;
        if (c + 1 < q->n && less(q->a[c + 1], q->a[c]))
            c++;
        if (!less(q->a[c], x))
            break;
        q->a[i] = q->a[c];
        i = c;
    }
    if (q->n > 0)
        q->a[i] = x;
    return top;
}

int rg_build(RGraph *g, size_t n, size_t m, const int *eu, const int *ev, const int *ew, int undirected) {
    int both = undirected != 0;
    size_t mm = both ? 2 * m : m;
    *g = (RGraph){n, mm, ccalloc(n + 1, sizeof(size_t)), cmalloc((mm ? mm : 1) * sizeof(int)),
                  cmalloc((mm ? mm : 1) * sizeof(int))};
    size_t *next = cmalloc((n ? n : 1) * sizeof *next);
    if (g->off == NULL || g->adj == NULL || g->w == NULL || next == NULL) {
        cfree(next);
        rg_free(g);
        return -1;
    }
    for (size_t k = 0; k < m; k++) {
        g->off[eu[k] + 1]++;
        if (both)
            g->off[ev[k] + 1]++;
    }
    for (size_t u = 0; u < n; u++)
        g->off[u + 1] += g->off[u];
    if (n > 0)
        memcpy(next, g->off, n * sizeof *next);
    for (size_t k = 0; k < m; k++)
        for (int back = 0; back <= both; back++) {
            int u = back ? ev[k] : eu[k], v = back ? eu[k] : ev[k];
            size_t p = next[u]++;
            g->adj[p] = v;
            g->w[p] = ew != NULL ? ew[k] : 1;
        }
    cfree(next);
    return 0;
}

void rg_free(RGraph *g) {
    cfree(g->off);
    cfree(g->adj);
    cfree(g->w);
    *g = (RGraph){0, 0, NULL, NULL, NULL};
}
