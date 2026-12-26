/* given.h: the helpers given to the tasks of Session 29, written in given.c: a heap of
 * items and a graph in compressed arrays, as built in Sessions 14 and 25. Nothing in
 * this file is a task. */
#ifndef GIVEN_H
#define GIVEN_H
#include <stddef.h>

/* ---- a binary min-heap of items (pri, val), ordered by pri and then by val ------- */
typedef struct {
    long long pri;
    int val;
} PItem;

typedef struct {
    PItem *a;
    size_t n, cap;
} PQ;

void pq_init(PQ *q);                        /* an empty heap */
void pq_free(PQ *q);
int pq_push(PQ *q, long long pri, int val); /* 0, or -1 if memory ran out */
PItem pq_pop(PQ *q);                        /* removes the smallest item; q not empty */

/* ---- a graph of the vertices 0 .. n-1 in compressed arrays ----------------------- */
/* The neighbours of u are adj[off[u]] .. adj[off[u + 1] - 1], in the order of the edge
 * list, with their weights at the same places of w. An undirected edge {u, v} is
 * stored twice, as u -> v and as v -> u. */
typedef struct {
    size_t n, m;            /* vertices, and entries of adj */
    size_t *off;            /* n + 1 offsets */
    int *adj;               /* m neighbours */
    int *w;                 /* m weights (all 1 if the edges had none) */
} RGraph;

/* builds g from the edges eu[k] -> ev[k], k < m, with weights ew[k] (ew may be NULL:
 * every weight 1); if undirected, each edge is stored both ways. -1 if out of memory */
int rg_build(RGraph *g, size_t n, size_t m, const int *eu, const int *ev,
             const int *ew, int undirected);
void rg_free(RGraph *g);
#endif
