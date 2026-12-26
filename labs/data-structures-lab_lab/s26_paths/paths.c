/* paths.c: shortest paths (Session 26): Dijkstra's algorithm with the heap of Session 14, and the Bellman-Ford
 * algorithm, with a negative cycle found when there is one. */
#include "bench.h"
#include "heap.h"
#include "paths.h"

long dijkstra(const Graph *g, int s, long long *dist, int *parent) {
    for (size_t v = 0; v < g->n; v++) {
        dist[v] = DIST_INF;
        parent[v] = -1;
    }
    Heap h;
    heap_init(&h);
    dist[s] = 0;
    long pops = 0;
    int ok = heap_push(&h, (Item){0, s}) == 0;      /* ok: no push has run out of memory */
    /* TODO 26.1: Pop the nearest item; pass it over if it is stale; else relax each edge out of its vertex, pushing every neighbour whose distance falls */
    (void)g;
    heap_free(&h);
    return ok ? pops : -1;
}

long bellman_ford(const Graph *g, int s, long long *dist, int *parent, int *x) {
    for (size_t v = 0; v < g->n; v++) {
        dist[v] = DIST_INF;
        parent[v] = -1;
    }
    dist[s] = 0;
    /* TODO 26.2: In each round, relax every edge out of every vertex reached, and remember a vertex whose distance fell; stop after a round with no change, or after round n */
    *x = -1;
    return 0;
}

long neg_cycle(const int *parent, size_t n, int x, int *cyc) {
    /* TODO 26.3: Step back n times from x; from there, step back round the cycle collecting its vertices, then turn the list round */
    (void)parent; (void)n; (void)x; (void)cyc;
    return 0;
}
