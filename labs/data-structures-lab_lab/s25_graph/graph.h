/* graph.h: a graph in compressed adjacency arrays, breadth-first and depth-first
 * search, and a topological order by Kahn's algorithm, with a cycle found when there
 * is none (Session 25). */
#ifndef GRAPH_H
#define GRAPH_H
#include <stddef.h>

/* A graph of the vertices 0 .. n-1. The neighbours of u are adj[off[u]] ..
 * adj[off[u + 1] - 1], in the order of the edge list the graph was built from, with
 * their weights at the same places of w (or w is NULL). An undirected edge {u, v} is
 * stored twice, as u -> v and as v -> u. */
typedef struct {
    size_t n;               /* vertices */
    size_t m;               /* entries of adj (two for an undirected edge) */
    size_t *off;            /* n + 1 offsets */
    int *adj;               /* m neighbours */
    int *w;                 /* m weights, or NULL */
} Graph;

/* step 25.1: builds g from the edges eu[k] -> ev[k], k < m, with weights ew[k] (ew may
 * be NULL); if undirected, each edge is stored in both directions. Counts the degrees,
 * turns them into offsets, then places each edge. -1 if memory ran out. */
int graph_build(Graph *g, size_t n, size_t m, const int *eu, const int *ev,
                const int *ew, int undirected);
void graph_free(Graph *g);                  /* given */
/* given: gt gets the transpose of g, every edge u -> v reversed to v -> u with its
 * weight; the predecessors of each vertex are listed in increasing order. -1 if memory
 * ran out. */
int graph_transpose(const Graph *g, Graph *gt);

/* step 25.2: breadth-first search from s, with a queue in an array of n: dist[v] gets
 * the number of edges of a shortest path from s to v (-1 if there is none) and
 * parent[v] the vertex before v on it (-1 for s and for the vertices not reached).
 * Returns the number of vertices reached, s included; -1 if memory ran out. */
long bfs(const Graph *g, int s, int *dist, int *parent);

/* given: the vertices of the path from s to t read back from parent, written into
 * path[0..k-1] from s to t; returns k (0 if t was not reached). */
size_t path_to(const int *parent, int s, int t, int *path);

/* step 25.3: depth-first search from s with an explicit stack, in the order of the
 * recursive version: the stack holds the path from s to the vertex being explored, and
 * next[u] is the place in adj of the next neighbour of u to try. order[] gets the
 * vertices in the order of their first visit, parent[v] the vertex from which v was
 * first visited (-1 for s and the vertices not reached). Returns the number visited;
 * -1 if memory ran out. */
long dfs(const Graph *g, int s, int *order, int *parent);

/* step 25.4: a topological order of a directed graph by Kahn's algorithm: start from
 * the vertices of in-degree 0 in increasing order, in a queue; take each from the
 * queue into order[], and lower the in-degree of its neighbours, adding to the queue
 * those that reach 0. Returns the length of the order, which is less than n if and
 * only if the graph has a cycle; -1 if memory ran out. */
long topo_kahn(const Graph *g, int *order);

/* step 25.5: a cycle of a directed graph g, from its transpose gt (every edge
 * reversed) and done[v], which is 1 for the vertices that topo_kahn put in its order.
 * Every vertex not done has a predecessor not done, so walk backwards from the
 * smallest vertex not done, each time to the first predecessor in gt that is not
 * done, until a vertex comes again: the vertices from its first visit to the end of
 * the walk, in reverse order, form a cycle of g. Writes them into cyc[0..k-1], so that
 * g has the edges cyc[0] -> cyc[1] -> ... -> cyc[k-1] -> cyc[0]; returns k, 0 if
 * every vertex is done, or -1 if memory ran out. */
long find_cycle(const Graph *gt, const unsigned char *done, int *cyc);
#endif
