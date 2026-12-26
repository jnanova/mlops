/* graph.c: a graph in compressed adjacency arrays (Session 25); breadth-first search, depth-first search with an
 * explicit stack, Kahn's topological order, and a cycle found when there is no such order. */
#include <string.h>
#include "bench.h"
#include "graph.h"

int graph_build(Graph *g, size_t n, size_t m, const int *eu, const int *ev, const int *ew, int undirected) {
    int both = undirected != 0;             /* 1: each edge is also stored the other way */
    size_t mm = both ? 2 * m : m;
    *g = (Graph){n, mm, ccalloc(n + 1, sizeof(size_t)), cmalloc(mm * sizeof(int)),
                 ew != NULL ? cmalloc(mm * sizeof(int)) : NULL};
    size_t *next = cmalloc(n * sizeof *next);
    if (g->off == NULL || g->adj == NULL || (ew != NULL && g->w == NULL) || next == NULL) {
        cfree(next);
        graph_free(g);
        return -1;
    }
    /* TODO 25.1: Count the degrees into off[u + 1], turn them into offsets by a running sum, then put each edge at the next free place of its vertex */
    (void)eu; (void)ev;
    cfree(next);
    return 0;
}

void graph_free(Graph *g) {
    cfree(g->off);
    cfree(g->adj);
    cfree(g->w);
    *g = (Graph){0, 0, NULL, NULL, NULL};
}

int graph_transpose(const Graph *g, Graph *gt) {
    int *eu = cmalloc(2 * g->m * sizeof *eu);   /* one block: the tails, then the heads */
    if (eu == NULL)
        return -1;
    int *ev = eu + g->m;
    for (size_t u = 0; u < g->n; u++)
        for (size_t p = g->off[u]; p < g->off[u + 1]; p++) {
            eu[p] = g->adj[p];                  /* the edge u -> adj[p], reversed */
            ev[p] = (int)u;
        }
    int r = graph_build(gt, g->n, g->m, eu, ev, g->w, 0);
    cfree(eu);
    return r;
}

long bfs(const Graph *g, int s, int *dist, int *parent) {
    /* TODO 25.2: Mark every vertex unreached; then take vertices from the front of a queue, and put at its back each neighbour reached for the first time */
    (void)g; (void)s; (void)dist; (void)parent;
    return -1;
}

size_t path_to(const int *parent, int s, int t, int *path) {
    size_t k = 1;
    for (int v = t; v != s; v = parent[v]) {    /* count the vertices */
        if (parent[v] < 0)
            return 0;                           /* t was not reached */
        k++;
    }
    size_t i = k;
    for (int v = t; i > 0; v = parent[v])       /* write them, t back to s */
        path[--i] = v;
    return k;
}

long dfs(const Graph *g, int s, int *order, int *parent) {
    size_t *next = cmalloc(2 * g->n * sizeof *next);    /* one block: next, then the stack */
    if (next == NULL)
        return -1;
    size_t *stack = next + g->n;
    /* TODO 25.3: Keep the path from s on a stack, and next[u] for each vertex; try the next neighbour of the top, go down to it if it is new, and back up when none is left */
    (void)s; (void)order; (void)parent; (void)stack;
    cfree(next);
    return -1;
}

long topo_kahn(const Graph *g, int *order) {
    /* TODO 25.4: Count the in-degrees; queue the vertices of in-degree 0; take each from the queue and lower the in-degrees of its neighbours. The order itself can be the queue */
    (void)g; (void)order;
    return -1;
}

long find_cycle(const Graph *gt, const unsigned char *done, int *cyc) {
    size_t v = 0;
    while (v < gt->n && done[v])            /* the smallest vertex not done */
        v++;
    if (v == gt->n)
        return 0;                           /* every vertex is done: there is no cycle */
    /* TODO 25.5: Walk backwards from v, recording when each vertex is reached, until one comes again; then turn the last part of the walk round and move it to the front */
    (void)done; (void)cyc;
    return -1;
}
