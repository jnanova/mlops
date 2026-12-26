/* floyd.c: all shortest paths by the Floyd-Warshall algorithm (Session 27, an extension). */
#include <stdint.h>
#include "floyd.h"

int fw_init(const Graph *g, long long *d, int *next) {
    size_t n = g->n;
    if (n > 0 && n > SIZE_MAX / n)
        return -1;
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++) {
            d[i * n + j] = i == j ? 0 : FW_INF;
            next[i * n + j] = i == j ? (int)i : -1;
        }
    for (size_t u = 0; u < n; u++)
        for (size_t p = g->off[u]; p < g->off[u + 1]; p++) {
            size_t v = (size_t)g->adj[p];
            if (g->w[p] < d[u * n + v]) {
                d[u * n + v] = g->w[p];
                next[u * n + v] = (int)v;
            }
        }
    return 0;
}

int floyd(size_t n, long long *d, int *next) {
    /* TODO 27.5: Three loops, k outside: if d[i][k] and d[k][j] are not FW_INF and their sum is less than d[i][j], take it, and next[i][j] = next[i][k]; then look for a negative diagonal entry */
    (void)n; (void)d; (void)next;
    return -1;
}

size_t fw_path(size_t n, const int *next, int i, int j, int *path) {
    /* TODO 27.6: If next[i][j] is -1 there is no path; else write i, and move i to next[i][j] until it is j */
    (void)n; (void)next; (void)i; (void)j; (void)path;
    return 0;
}
