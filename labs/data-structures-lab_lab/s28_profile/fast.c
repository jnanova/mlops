/* fast.c: Kruskal's algorithm with the counting sort of Session 18 (Session 28). */
#include "bench.h"
#include "dsu.h"
#include "lsort.h"
#include "fast.h"

long kruskal_counting(size_t n, size_t m, const int *eu, const int *ev, const int *ew, int maxw, int *tree,
                      long long *total) {
    for (size_t k = 0; k < m; k++)
        if (ew[k] < 0 || ew[k] > maxw)
            return -1;                      /* counting sort needs every key in 0 .. maxw */
    Rec *in = cmalloc((m > 0 ? m : 1) * sizeof *in), *out = ccalloc(m > 0 ? m : 1, sizeof *out);
    DSU d;
    if (in == NULL || out == NULL || dsu_init(&d, n, 1, 1) != 0) {
        cfree(in);
        cfree(out);
        return -1;
    }
    long kept = 0;
    *total = 0;
    /* TODO 28.1: Make the records (ew[k], k) in in[], sort them with counting_sort into out[], then keep the edges as in step 27.1, with k = out[i].val */
    (void)eu; (void)ev; (void)tree;
    dsu_free(&d);
    cfree(in);
    cfree(out);
    return kept;
}
