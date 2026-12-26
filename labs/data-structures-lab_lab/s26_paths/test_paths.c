/* test_paths.c: tests of paths.c (Session 26). The random tests use the same seeds as test_paths.py, and must give
 * the same totals. The distances are checked against the Floyd-Warshall algorithm, written here as a reference. */
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "paths.h"

#define MAXN 30
#define MAXM (4 * MAXN)
#define BIG 1000000000000LL             /* the reference clamps distances at -BIG, so that they cannot overflow */
static int EU[MAXM], EV[MAXM], EW[MAXM];

/* a random graph: n in 1 .. 30, m in 0 .. 4n edges u -> v with weights lo .. hi, drawn in the same order as
 * rand_edges in test_paths.py */
static size_t rand_edges(size_t *m, int lo, int hi) {
    size_t n = 1 + rng_below(MAXN);
    *m = rng_below(4 * n + 1);
    for (size_t k = 0; k < *m; k++) {
        EU[k] = (int)rng_below(n);
        EV[k] = (int)rng_below(n);
        EW[k] = lo + (int)rng_below((uint64_t)(hi - lo + 1));
    }
    return n;
}

static void fill_ll(long long *a, size_t n, long long x) {
    for (size_t i = 0; i < n; i++)
        a[i] = x;
}

static void fill_int(int *a, size_t n, int x) {
    for (size_t i = 0; i < n; i++)
        a[i] = x;
}

/* the reference: all shortest distances by Floyd-Warshall, DIST_INF where there is no path */
static void floyd(const Graph *g, long long d[MAXN][MAXN]) {
    size_t n = g->n;
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++)
            d[i][j] = i == j ? 0 : DIST_INF;
    for (size_t u = 0; u < n; u++)
        for (size_t p = g->off[u]; p < g->off[u + 1]; p++)
            if (g->w[p] < d[u][g->adj[p]])
                d[u][g->adj[p]] = g->w[p];
    for (size_t k = 0; k < n; k++)
        for (size_t i = 0; i < n; i++)
            for (size_t j = 0; j < n; j++)
                if (d[i][k] != DIST_INF && d[k][j] != DIST_INF && d[i][k] + d[k][j] < d[i][j])
                    d[i][j] = d[i][k] + d[k][j] < -BIG ? -BIG : d[i][k] + d[k][j];
}

/* the weight of the lightest edge u -> v, or DIST_INF if there is none */
static long long edge_w(const Graph *g, int u, int v) {
    long long best = DIST_INF;
    for (size_t p = g->off[u]; p < g->off[u + 1]; p++)
        if (g->adj[p] == v && g->w[p] < best)
            best = g->w[p];
    return best;
}

/* every vertex reached but s has a parent joined to it by an edge that gives its distance */
static int parents_ok(const Graph *g, int s, const long long *dist, const int *parent) {
    for (size_t v = 0; v < g->n; v++) {
        if (dist[v] == DIST_INF || (int)v == s) {
            if (parent[v] != -1)
                return 0;
            continue;
        }
        int u = parent[v];
        int found = 0;
        for (size_t p = u < 0 ? 0 : g->off[u]; u >= 0 && p < g->off[u + 1]; p++)
            found |= g->adj[p] == (int)v && dist[u] + g->w[p] == dist[v];
        if (!found)
            return 0;
    }
    return 1;
}

static void test_fixed(void) {
    /* Dijkstra's example of Lecture 40 (CLRS): s, t, x, y, z = 0 .. 4 */
    int du[] = {0, 0, 1, 1, 3, 3, 3, 2, 4, 4}, dv[] = {1, 3, 2, 3, 1, 2, 4, 4, 2, 0};
    int dw[] = {10, 5, 1, 2, 3, 9, 2, 4, 6, 7};
    Graph g;
    graph_build(&g, 5, 10, du, dv, dw, 0);
    long long dist[5];
    int parent[5], x;
    long long want[] = {0, 8, 9, 5, 7};
    int wpar[] = {-1, 3, 1, 0, 3};
    CHECK_INT(dijkstra(&g, 0, dist, parent), 8);    /* 5 settled; stale: (t, 10), (x, 13), (x, 14) */
    for (int v = 0; v < 5; v++) {
        CHECK_INT(dist[v], want[v]);
        CHECK_INT(parent[v], wpar[v]);
    }
    graph_free(&g);
    /* the Bellman-Ford example of Lecture 41 (CLRS), with negative weights and no negative cycle */
    int bu[] = {0, 0, 1, 1, 1, 2, 3, 3, 4, 4}, bv[] = {1, 3, 2, 3, 4, 1, 2, 4, 2, 0};
    int bw[] = {6, 7, 5, 8, -4, -2, -3, 9, 7, 2};
    graph_build(&g, 5, 10, bu, bv, bw, 0);
    long long bwant[] = {0, 2, 4, 7, -2};
    CHECK(bellman_ford(&g, 0, dist, parent, &x) <= 5 && x == -1);
    for (int v = 0; v < 5; v++)
        CHECK_INT(dist[v], bwant[v]);
    CHECK(parents_ok(&g, 0, dist, parent));
    graph_free(&g);
    /* a negative cycle 1 -> 2 -> 1 of weight -1, reached from 0; 3 hangs off it */
    int nu[] = {0, 1, 2, 2}, nv[] = {1, 2, 1, 3}, nw[] = {1, -2, 1, 1};
    graph_build(&g, 4, 4, nu, nv, nw, 0);
    int cyc[4];
    CHECK_INT(bellman_ford(&g, 0, dist, parent, &x), 4);
    CHECK(x >= 0);
    long k = x >= 0 ? neg_cycle(parent, 4, x, cyc) : 0;
    CHECK_INT(k, 2);
    CHECK(k == 2 && ((cyc[0] == 1 && cyc[1] == 2) || (cyc[0] == 2 && cyc[1] == 1)));
    graph_free(&g);
    /* not reached, and a single vertex */
    int ou[] = {1}, ov[] = {0}, ow[] = {3};
    graph_build(&g, 2, 1, ou, ov, ow, 0);
    CHECK_INT(dijkstra(&g, 0, dist, parent), 1);
    CHECK(dist[1] == DIST_INF && parent[1] == -1);
    CHECK(bellman_ford(&g, 0, dist, parent, &x) == 1 && x == -1 && dist[1] == DIST_INF);
    graph_free(&g);
}

static void test_random(void) {
    static long long ref[MAXN][MAXN];
    long long dd[MAXN], bd[MAXN];
    int dp[MAXN], bp[MAXN], cyc[MAXN], x;
    Graph g;

    rng_seed(261);                          /* weights 0 .. 9: both algorithms against Floyd-Warshall */
    long long reached = 0, sumd = 0, pops = 0, rounds = 0;
    int bad = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m, 0, 9);
        int s = (int)rng_below(n);
        graph_build(&g, n, m, EU, EV, EW, t % 2);
        floyd(&g, ref);
        fill_ll(dd, MAXN, -1);
        fill_int(dp, MAXN, -2);
        pops += dijkstra(&g, s, dd, dp);
        rounds += bellman_ford(&g, s, bd, bp, &x);
        bad += x != -1 || !parents_ok(&g, s, dd, dp) || !parents_ok(&g, s, bd, bp);
        for (size_t v = 0; v < n; v++) {
            bad += dd[v] != ref[s][v] || bd[v] != ref[s][v];
            if (dd[v] != DIST_INF) {
                reached++;
                sumd += dd[v];
            }
        }
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  weights 0..9: %lld vertices reached, sum of dist %lld; %lld pops, %lld rounds\n", reached, sumd,
           pops, rounds);

    rng_seed(262);                          /* weights -5 .. 9 with no cycle (edges go up a ranking) */
    sumd = rounds = reached = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m, -5, 9);
        int rank[MAXN];
        for (size_t v = 0; v < n; v++)
            rank[v] = (int)v;
        for (size_t i = n - 1; i > 0; i--) {   /* Fisher-Yates */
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
        int s = (int)rng_below(n);
        graph_build(&g, n, mm, EU, EV, EW, 0);
        floyd(&g, ref);
        rounds += bellman_ford(&g, s, bd, bp, &x);
        bad += x != -1 || !parents_ok(&g, s, bd, bp);
        for (size_t v = 0; v < n; v++) {
            bad += bd[v] != ref[s][v];
            if (bd[v] != DIST_INF) {
                reached++;
                sumd += bd[v];
            }
        }
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  weights -5..9, no cycle: %lld vertices reached, sum of dist %lld, %lld rounds\n", reached, sumd,
           rounds);

    rng_seed(263);                          /* weights -3 .. 9: many graphs have a negative cycle */
    long long found = 0, cyclen = 0, h = 0;
    rounds = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m, -3, 9);
        graph_build(&g, n, m, EU, EV, EW, 0);
        floyd(&g, ref);
        int want = 0;                       /* the reference: a vertex reached from 0 lies on a negative cycle */
        for (size_t v = 0; v < n; v++)
            want |= ref[0][v] != DIST_INF && ref[v][v] < 0;
        rounds += bellman_ford(&g, 0, bd, bp, &x);
        bad += (x >= 0) != want;
        if (x >= 0) {
            long k = neg_cycle(bp, n, x, cyc);
            long long sum = 0;
            unsigned char seen[MAXN] = {0};
            for (long i = 0; i < k; i++) {
                long long w = edge_w(&g, cyc[i], cyc[(i + 1) % k]);
                bad += w == DIST_INF || seen[cyc[i]];
                seen[cyc[i]] = 1;
                sum += w == DIST_INF ? 0 : w;
                h += (i + 1) * (cyc[i] + 1);
            }
            bad += sum >= 0;
            found++;
            cyclen += k;
        } else {
            for (size_t v = 0; v < n; v++)
                bad += bd[v] != ref[0][v];
        }
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  weights -3..9: %lld negative cycles found, %lld vertices in all, checksum %lld;\n"
           "  %lld rounds\n", found, cyclen, h, rounds);
}

int main(void) {
    test_fixed();
    test_random();
    CHECK_INT(heap_now, 0);                 /* everything allocated was freed */
    return report("test_paths");
}
