/* practice.c: the practice practical test of Session 29: merging k sorted runs with a heap, and two colours for a
 * graph by breadth-first search. */
#include "bench.h"
#include "practice.h"

long merge_k(const long long *const *runs, const size_t *len, size_t k, long long *out) {
    size_t *pos = ccalloc(k > 0 ? k : 1, sizeof *pos);  /* pos[i]: the place in run i of its value in the heap */
    PQ q;
    pq_init(&q);
    long n = pos != NULL ? 0 : -1;
    for (size_t i = 0; n == 0 && i < k; i++)            /* the first value of each run that has one */
        if (len[i] > 0 && pq_push(&q, runs[i][0], (int)i) != 0)
            n = -1;
    /* TODO 29.1: While the heap is not empty: pop the item (value, i), write the value to out[n++], move pos[i] on, and push the next value of run i if it has one */
    (void)out;
    pq_free(&q);
    cfree(pos);
    return n;
}

int two_colour(const RGraph *g, int *colour) {
    int *q = cmalloc((g->n > 0 ? g->n : 1) * sizeof *q);   /* the queue of the search */
    if (q == NULL)
        return -1;
    for (size_t v = 0; v < g->n; v++)
        colour[v] = -1;                                     /* -1: not coloured yet */
    int ok = 1;
    /* TODO 29.2: For each vertex v not yet coloured: colour it 0 and search from it with the queue q, giving each neighbour not yet coloured the other colour; a neighbour of the same colour means that no colouring exists */
    ok = 0;
    cfree(q);
    return ok;
}
