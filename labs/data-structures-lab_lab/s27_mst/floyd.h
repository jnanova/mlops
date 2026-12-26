/* floyd.h: all shortest paths by the Floyd-Warshall algorithm (Session 27, an
 * extension), on the graphs of Session 25. d and next are n x n matrices stored row
 * by row: the entry (i, j) of d is d[i * n + j]. */
#ifndef FLOYD_H
#define FLOYD_H
#include <limits.h>
#include "graph.h"

#define FW_INF LLONG_MAX        /* no path */

/* given: d gets the weight of the lightest edge i -> j (FW_INF if there is none, and
 * 0 on the diagonal unless a loop i -> i is lighter), and next[i][j] = j where there
 * is an edge, i on the diagonal, -1 elsewhere. Returns -1 if n * n overflows. */
int fw_init(const Graph *g, long long *d, int *next);

/* step 27.5: for k = 0 .. n-1 and every pair (i, j), if the way from i to j through k
 * is shorter, d[i][j] = d[i][k] + d[k][j] and next[i][j] = next[i][k]. Afterwards
 * d[i][j] is the length of a shortest path from i to j, and next[i][j] the vertex
 * after i on it. Returns 1 if some d[i][i] < 0, that is, if there is a negative cycle,
 * else 0. (On a negative cycle the entries can fall fast; at 30 vertices or fewer, as
 * in the tests, they stay within long long.) */
int floyd(size_t n, long long *d, int *next);

/* step 27.6: a shortest path from i to j, read from next: path[0] = i, then
 * next[i][j], and so on to j. Returns its number of vertices, 0 if there is none. */
size_t fw_path(size_t n, const int *next, int i, int j, int *path);
#endif
