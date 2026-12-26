/* dsu.h: disjoint sets of the elements 0 .. n-1 (union-find) as a forest in an array, with union by rank and path
 * compression, each of which can be switched off to measure what it does (Session 16). */
#ifndef DSU_H
#define DSU_H
#include <stddef.h>

typedef struct {
    size_t *parent;                     /* parent[x] == x: x is the root of its tree, which names its set */
    unsigned char *rank;                /* an upper bound on the height of the tree of a root */
    size_t n, sets;                     /* elements, and sets */
    long long steps;                    /* the links followed by dsu_find (the first pass only) */
    int by_rank, compress;              /* 1: use union by rank / path compression; 0: do not */
} DSU;

int dsu_init(DSU *d, size_t n, int by_rank, int compress);  /* n singletons {0} .. {n-1}; -1 if out of memory */
void dsu_free(DSU *d);
size_t dsu_find(DSU *d, size_t x);      /* the root of the tree of x; with compress, every node of the path is then
                                           made a child of the root */
int dsu_union(DSU *d, size_t x, size_t y);  /* joins the sets of x and y: 1 if they were two sets, 0 if one. Without
                                               union by rank the root of y goes under the root of x; with it, the root
                                               of smaller rank goes under the other, and on equal ranks the root of y
                                               goes under the root of x, whose rank grows by 1 */
size_t dsu_height(const DSU *d);        /* the height of the tallest tree (0 for singletons), in O(n) */

/* The regions of an image of h rows of w characters: a region is a largest group of '#' pixels joined through their
 * left, right, upper and lower neighbours. label[r * w + c] gets the number of the region of pixel (r, c), counting
 * regions in the order of their first pixel row by row, or -1 for a '.' pixel. d must be a DSU of h * w elements.
 * Returns the number of regions. */
size_t label_regions(DSU *d, char *const *rows, size_t h, size_t w, long *label);
#endif
