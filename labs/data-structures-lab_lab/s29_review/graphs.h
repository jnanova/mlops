/* graphs.h: two more tasks on graphs for the review of Session 29: the critical path
 * of a plan of tasks, and the widest path. The helpers are in given.h. */
#ifndef GRAPHS_H
#define GRAPHS_H
#include <limits.h>
#include <stddef.h>
#include "given.h"

/* ---- 29C: the critical path of a plan of tasks ----------------------------------- */
/* task 29.3: g is directed, with an edge u -> v when task u must end before task v can
 * start, and task v takes dur[v] >= 1 units of time. With as many workers as needed,
 * each task starts when the last of its predecessors ends. Kahn's algorithm (Session
 * 25) takes the tasks in a topological order, with a queue that starts with the tasks
 * of in-degree 0 in increasing order; for each task u taken, each edge u -> v may
 * raise finish[v] to finish[u] + dur[v]. finish[v] gets the earliest time at which v
 * can end, and prev[v] its predecessor that ends last (-1 if it has none; of two that
 * end at the same time, the one taken first). Returns the time at which the last task
 * ends (0 if there are none), -1 if g has a cycle, or -2 if memory ran out. */
long long critical_path(const RGraph *g, const int *dur, long long *finish, int *prev);

/* ---- 29D: the widest path -------------------------------------------------------- */
#define WIDE_INF LLONG_MAX

/* task 29.4: g is undirected, and the weight of an edge is its capacity (at least 1),
 * say the heaviest load a road can carry. The width of a path is the smallest capacity
 * on it. width[v] gets the largest width of a path from s to v (WIDE_INF for s, 0 if v
 * is not reached) and parent[v] the vertex before v on such a path (-1 for s and the
 * vertices not reached). As Dijkstra's algorithm of Session 26, with stale items passed
 * over, but the heap gives out the widest item first (its pri is -width) and a path is
 * extended by the smaller of two widths, not by a sum. Returns the number of vertices
 * reached, s included, or -1 if memory ran out. */
long widest(const RGraph *g, int s, long long *width, int *parent);
#endif
