/* mst.h: minimum spanning trees (Session 27): Kruskal's algorithm with the disjoint
 * sets of Session 16, and Prim's algorithm with the heap of Session 14, on the
 * undirected graphs of Session 25. */
#ifndef MST_H
#define MST_H
#include "graph.h"

/* step 27.1: Kruskal's algorithm on the vertices 0 .. n-1 and the m edges eu[k] - ev[k]
 * of weight ew[k]. It takes the edges in increasing order of weight, equal weights in
 * the order of k, and keeps an edge whenever it joins two trees of the forest, until
 * only `trees` trees are left: 1 gives a minimum spanning tree (a forest if the graph
 * is not connected). The numbers k of the edges kept go into tree[], in the order in
 * which they were kept, and their total weight into *total. Returns how many edges
 * were kept, or -1 if memory ran out. */
long kruskal(size_t n, size_t m, const int *eu, const int *ev, const int *ew,
             size_t trees, int *tree, long long *total);

/* step 27.2: Prim's algorithm from s on the undirected graph g. parent[v] gets the
 * vertex that joined v to the tree, and key[v] the weight of that edge (-1 and 0 for
 * s and for the vertices not reached). The heap holds items (weight, vertex): a vertex
 * is pushed again each time a lighter edge to it is found, and an item whose vertex
 * is already in the tree is passed over. The total weight of the tree goes into
 * *total. Returns the number of vertices in the tree, or -1 if memory ran out. */
long prim(const Graph *g, int s, int *parent, int *key, long long *total);
#endif
