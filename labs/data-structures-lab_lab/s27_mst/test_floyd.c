/* test_floyd.c: tests of floyd.c (Session 27, an extension). The random tests use the same seeds as test_floyd.py,
 * and must give the same totals. The distances are checked against n rounds of relaxing every edge from each vertex
 * (the Bellman-Ford algorithm, written here as a reference). */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "floyd.h"

#define MAXN 30
#define MAXM (4 * MAXN)
static int EU[MAXM], EV[MAXM], EW[MAXM];
static long long D[MAXN * MAXN];
static int NEXT[MAXN * MAXN];

static size_t rand_edges(size_t *m, int lo, int hi) {     /* as rand_edges in test_floyd.py */
    size_t n = 1 + rng_below(MAXN);
    *m = rng_below(4 * n + 1);
    for (size_t k = 0; k < *m; k++) {
        EU[k] = (int)rng_below(n);
        EV[k] = (int)rng_below(n);
        EW[k] = lo + (int)rng_below((uint64_t)(hi - lo + 1));
    }
    return n;
}

/* the reference: n rounds of relaxing every edge from s; returns 1 if round n + 1 could still lower a distance */
static int relax_all(size_t n, size_t m, int s, long long *dist) {
    for (size_t v = 0; v < n; v++)
        dist[v] = (int)v == s ? 0 : FW_INF;
    for (size_t round = 0; round <= n; round++) {
        int changed = 0;
        for (size_t k = 0; k < m; k++)
            if (dist[EU[k]] != FW_INF && dist[EU[k]] + EW[k] < dist[EV[k]]) {
                dist[EV[k]] = dist[EU[k]] + EW[k];
                changed = 1;
            }
        if (!changed)
            return 0;
    }
    return 1;
}

/* the weight of the lightest edge u -> v, or FW_INF */
static long long edge_w(const Graph *g, int u, int v) {
    long long best = FW_INF;
    for (size_t p = g->off[u]; p < g->off[u + 1]; p++)
        if (g->adj[p] == v && g->w[p] < best)
            best = g->w[p];
    return best;
}

static void test_fixed(void) {
    /* the graph of Lecture 42, its vertices 1 .. 4 numbered 0 .. 3 */
    int eu[] = {0, 0, 1, 2, 3, 3}, ev[] = {1, 2, 2, 3, 2, 0}, ew[] = {3, 8, 2, 1, 6, 2};
    long long want[] = {0, 3, 5, 6, 5, 0, 2, 3, 3, 6, 0, 1, 2, 5, 6, 0};
    int wnext[] = {0, 1, 1, 1, 2, 1, 2, 2, 3, 3, 2, 3, 0, 0, 2, 3}, path[4];
    Graph g;
    graph_build(&g, 4, 6, eu, ev, ew, 0);
    fw_init(&g, D, NEXT);
    CHECK_INT(floyd(4, D, NEXT), 0);
    CHECK(memcmp(D, want, sizeof want) == 0);
    CHECK(memcmp(NEXT, wnext, sizeof wnext) == 0);
    CHECK_INT(fw_path(4, NEXT, 1, 0, path), 4);     /* 2 -> 3 -> 4 -> 1 in the numbers of the lecture */
    CHECK(path[0] == 1 && path[1] == 2 && path[2] == 3 && path[3] == 0);
    CHECK_INT(fw_path(4, NEXT, 2, 2, path), 1);
    graph_free(&g);
    int nu[] = {0, 1}, nv[] = {1, 0}, nw[] = {2, -3};   /* a negative cycle 0 -> 1 -> 0; and no path into 2 */
    graph_build(&g, 3, 2, nu, nv, nw, 0);
    fw_init(&g, D, NEXT);
    CHECK_INT(floyd(3, D, NEXT), 1);
    CHECK(D[0 * 3 + 2] == FW_INF && fw_path(3, NEXT, 0, 2, path) == 0);
    graph_free(&g);
}

static void test_random(void) {
    long long dist[MAXN], reached = 0, sumd = 0, hops = 0;
    int path[MAXN + 1], bad = 0;
    Graph g;
    for (int seed = 273; seed <= 274; seed++) {
        rng_seed((uint64_t)seed);           /* 273: weights 0 .. 9; 274: -5 .. 9 with no cycle */
        for (int t = 0; t < 100; t++) {
            size_t m, n = rand_edges(&m, seed == 273 ? 0 : -5, 9);
            if (seed == 274) {              /* edges up a random ranking: no cycle at all */
                int rank[MAXN];
                for (size_t v = 0; v < n; v++)
                    rank[v] = (int)v;
                for (size_t i = n - 1; i > 0; i--) {
                    size_t j = rng_below(i + 1);
                    int tmp = rank[i];
                    rank[i] = rank[j];
                    rank[j] = tmp;
                }
                size_t mm = 0;
                for (size_t e = 0; e < m; e++)
                    if (EU[e] != EV[e]) {
                        int lo = rank[EU[e]] < rank[EV[e]] ? EU[e] : EV[e], hi = EU[e] + EV[e] - lo;
                        EU[mm] = lo;
                        EV[mm] = hi;
                        EW[mm++] = EW[e];
                    }
                m = mm;
            }
            graph_build(&g, n, m, EU, EV, EW, 0);
            fw_init(&g, D, NEXT);
            bad += floyd(n, D, NEXT) != 0;
            for (size_t s = 0; s < n; s++) {
                relax_all(n, m, (int)s, dist);
                for (size_t v = 0; v < n; v++) {
                    bad += D[s * n + v] != dist[v];
                    if (dist[v] == FW_INF)
                        continue;
                    size_t k = fw_path(n, NEXT, (int)s, (int)v, path);  /* a path of the right length */
                    long long len = 0;
                    for (size_t i = 0; i + 1 < k; i++)
                        len += edge_w(&g, path[i], path[i + 1]);
                    bad += k == 0 || k > n || path[0] != (int)s || path[k - 1] != (int)v || len != dist[v];
                    reached++;
                    sumd += dist[v];
                    hops += (long long)k - 1;
                }
            }
            graph_free(&g);
        }
    }
    CHECK_INT(bad, 0);
    printf("  floyd: 200 random graphs, %lld pairs joined, sum of dist %lld,\n"
           "  %lld edges on the paths\n", reached, sumd, hops);

    rng_seed(275);                          /* weights -3 .. 9: a negative cycle, or not */
    long long found = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m, -3, 9);
        int want = 0;
        for (size_t s = 0; s < n && !want; s++)
            want = relax_all(n, m, (int)s, dist);
        graph_build(&g, n, m, EU, EV, EW, 0);
        fw_init(&g, D, NEXT);
        int got = floyd(n, D, NEXT);
        bad += got != want;
        found += got;
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  floyd: 100 random graphs with weights -3..9, %lld with a negative cycle\n", found);
}

int main(void) {
    test_fixed();
    test_random();
    CHECK_INT(heap_now, 0);                 /* everything allocated was freed */
    return report("test_floyd");
}
