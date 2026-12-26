/* practice.h: two practice tasks to do in one hour, without help (Session 29):
 * one task from Units 1 to 5 and one from Unit 6, each in C and in Python, and
 * a question on the output of the benchmark. The helpers are in given.h. */
#ifndef PRACTICE_H
#define PRACTICE_H
#include <stddef.h>
#include "given.h"

/* ---- 29A: merging k sorted runs with a heap -------------------------------------- */
/* task 29.1: merges the k runs runs[i][0 .. len[i]-1], each sorted in increasing order,
 * into out[], which has room for all their values, with a heap of at most k items
 * (value, i), one for the next value of each run not yet used up: pop the smallest,
 * write its value, and push the next value of the same run. Equal values come out in
 * the order of their runs. Returns the number of values written, or -1 if memory ran
 * out. */
long merge_k(const long long *const *runs, const size_t *len, size_t k, long long *out);

/* ---- 29B: two colours for a graph ------------------------------------------------ */
/* task 29.2: colours the vertices of the undirected graph g with 0 and 1 so that every
 * edge joins two different colours, by breadth-first search: for v = 0, 1, ..., n-1 not
 * yet coloured, give v colour 0 and search from it, giving each neighbour found the
 * other colour from the vertex it was found from. Returns 1 if that worked (colour[]
 * holds the colours), 0 if an edge joins two vertices of the same colour (the graph has
 * a cycle of odd length, and no such colouring exists), or -1 if memory ran out. */
int two_colour(const RGraph *g, int *colour);
#endif
