/* dsu.c: disjoint sets with union by rank and path compression, and the regions of an image (Session 16). */
#include "bench.h"
#include "dsu.h"

int dsu_init(DSU *d, size_t n, int by_rank, int compress) {
    *d = (DSU){cmalloc(n * sizeof(size_t)), ccalloc(n, 1), n, n, 0, by_rank, compress};
    if (n > 0 && (d->parent == NULL || d->rank == NULL)) {
        dsu_free(d);
        return -1;
    }
    for (size_t x = 0; x < n; x++)
        d->parent[x] = x;
    return 0;
}

void dsu_free(DSU *d) {
    cfree(d->parent);
    cfree(d->rank);
    d->parent = NULL;
    d->rank = NULL;
}

size_t dsu_find(DSU *d, size_t x) {
    /* TODO 16.1: Walk up from x to the root, counting each link followed in d->steps; then, if d->compress, walk the path again and make each node point to the root */
    (void)d; return x;
}

int dsu_union(DSU *d, size_t x, size_t y) {
    size_t rx = dsu_find(d, x), ry = dsu_find(d, y);
    /* TODO 16.2: If the roots are equal, return 0. With union by rank, make rx the root of larger rank (swap if needed); put ry under rx, raise rx's rank on equal ranks; one set fewer */
    (void)rx; (void)ry; return 0;
}

size_t dsu_height(const DSU *d) {
    long *depth = cmalloc(d->n * sizeof *depth);    /* depth[x]: the links from x to its root, -1 if not known yet */
    size_t best = 0;
    if (depth == NULL)
        return 0;
    for (size_t x = 0; x < d->n; x++)
        depth[x] = d->parent[x] == x ? 0 : -1;
    for (size_t x = 0; x < d->n; x++) {
        size_t y = x;                               /* walk up to the first node of known depth ... */
        long k = 0;
        while (depth[y] < 0) {
            y = d->parent[y];
            k++;
        }
        long top = depth[y] + k;                    /* ... then fill in the depths on the way, from x down */
        for (y = x; depth[y] < 0; y = d->parent[y])
            depth[y] = top--;
        if ((size_t)depth[x] > best)
            best = (size_t)depth[x];
    }
    cfree(depth);
    return best;
}

size_t label_regions(DSU *d, char *const *rows, size_t h, size_t w, long *label) {
    size_t k = 0;
    /* TODO 16.3: For every '#' pixel, join it with its right and its lower neighbour when they are '#' too (pixel (r, c) is element r * w + c) */
    (void)d; (void)rows;
    long *num = cmalloc(h * w * sizeof *num);  /* num[root]: the number of the region of that root, or -1 */
    if (num == NULL)
        return 0;
    for (size_t i = 0; i < h * w; i++)
        num[i] = -1;
    /* TODO 16.4: Row by row, give each '#' pixel the number of its root's region, starting a new number when the root has none yet; '.' pixels get -1 */
    (void)label;
    cfree(num);
    return k;
}
