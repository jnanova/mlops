/* paths.h: shortest paths in a weighted graph of Session 25 (Session 26): Dijkstra's
 * algorithm with the heap of Session 14, and the Bellman-Ford algorithm, with a
 * negative cycle found when there is one. The weight of the edge at adj[p] is w[p]. */
#ifndef PATHS_H
#define PATHS_H
#include <limits.h>
#include "graph.h"

#define DIST_INF LLONG_MAX      /* the distance of a vertex not reached */

/* step 26.1: Dijkstra's algorithm from s; every weight must be >= 0. dist[v] gets the
 * length of a shortest path from s to v (DIST_INF if there is none), and parent[v] the
 * vertex before v on it (-1 for s and for the vertices not reached). The heap holds
 * items (distance, vertex): a vertex is pushed again each time its distance falls,
 * and an item whose distance is more than dist[v] when it is popped is passed over.
 * Returns the number of items popped, or -1 if memory ran out. */
long dijkstra(const Graph *g, int s, long long *dist, int *parent);

/* step 26.2: the Bellman-Ford algorithm from s; weights may be negative. It relaxes
 * every edge from a vertex reached, in the order of adj, in rounds, at most n of them,
 * and stops after a round that changes nothing. Returns the number of rounds made.
 * *x is -1 if the last round changed nothing: then dist and parent are as for
 * dijkstra. Otherwise round n still lowered a distance, so a negative cycle can be
 * reached from s, and *x is a vertex whose distance fell in round n. */
long bellman_ford(const Graph *g, int s, long long *dist, int *parent, int *x);

/* step 26.3: the negative cycle that bellman_ford found, from its parents and x:
 * follow parent n times from x, which ends on the cycle, then follow parent round the
 * cycle back to where it started. Writes the cycle into cyc[0..k-1] in the direction
 * of the edges, cyc[0] -> cyc[1] -> ... -> cyc[k-1] -> cyc[0], and returns k. */
long neg_cycle(const int *parent, size_t n, int x, int *cyc);
#endif
