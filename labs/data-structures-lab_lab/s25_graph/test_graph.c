/* test_graph.c: tests of graph.c (Session 25). The random tests use the same seeds as test_graph.py, and must give
 * the same totals. */
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "graph.h"

#define MAXN 60
#define MAXM (3 * MAXN)
static int EU[MAXM], EV[MAXM], EW[MAXM];

/* a random graph: n in 1 .. 60, m in 0 .. 3n edges u -> v with weights 1 .. 9 (loops and repeats allowed); the
 * numbers are drawn in the same order as rand_edges in test_graph.py */
static size_t rand_edges(size_t *m) {
    size_t n = 1 + rng_below(MAXN);
    *m = rng_below(3 * n + 1);
    for (size_t k = 0; k < *m; k++) {
        EU[k] = (int)rng_below(n);
        EV[k] = (int)rng_below(n);
        EW[k] = 1 + (int)rng_below(9);
    }
    return n;
}

static void fill(int *a, size_t n, int x) {     /* so that a step not written yet leaves no garbage behind */
    for (size_t i = 0; i < n; i++)
        a[i] = x;
}

static int has_edge(const Graph *g, int u, int v) {
    for (size_t p = g->off[u]; p < g->off[u + 1]; p++)
        if (g->adj[p] == v)
            return 1;
    return 0;
}

/* ---- 25.1 */
static void test_build(void) {
    int eu[] = {0, 2, 0, 1, 3}, ev[] = {1, 0, 3, 2, 2}, ew[] = {5, 6, 7, 8, 9};
    Graph g;
    CHECK_INT(graph_build(&g, 4, 5, eu, ev, ew, 0), 0);
    size_t off[] = {0, 2, 3, 4, 5};
    int adj[] = {1, 3, 2, 0, 2}, w[] = {5, 7, 8, 6, 9};
    CHECK_INT(g.n, 4);
    CHECK_INT(g.m, 5);
    for (int i = 0; i <= 4; i++)
        CHECK_INT(g.off[i], off[i]);
    for (int p = 0; p < 5; p++) {
        CHECK_INT(g.adj[p], adj[p]);
        CHECK_INT(g.w[p], w[p]);
    }
    graph_free(&g);
    CHECK_INT(graph_build(&g, 4, 5, eu, ev, NULL, 1), 0);   /* undirected, no weights */
    size_t uoff[] = {0, 3, 5, 8, 10};
    int uadj[] = {1, 2, 3, 0, 2, 0, 1, 3, 0, 2};
    CHECK_INT(g.m, 10);
    CHECK(g.w == NULL);
    for (int i = 0; i <= 4; i++)
        CHECK_INT(g.off[i], uoff[i]);
    for (int p = 0; p < 10; p++)
        CHECK_INT(g.adj[p], uadj[p]);
    graph_free(&g);
    CHECK_INT(graph_build(&g, 3, 0, NULL, NULL, NULL, 0), 0);  /* no edges */
    CHECK(g.off[0] == 0 && g.off[3] == 0);
    graph_free(&g);

    rng_seed(251);                          /* against the edges listed again, vertex by vertex */
    long long entries = 0, h = 0;
    int bad = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m);
        int und = t % 2;
        if (graph_build(&g, n, m, EU, EV, EW, und) != 0) {
            bad++;
            continue;
        }
        bad += g.off[0] != 0 || g.off[n] != (und ? 2 * m : m) || g.m != g.off[n];
        for (size_t u = 0; u < n; u++) {
            size_t p = g.off[u];
            for (size_t k = 0; k < m; k++)
                for (int back = 0; back <= und; back++) {
                    int a = back ? EV[k] : EU[k], b = back ? EU[k] : EV[k];
                    if ((size_t)a != u)
                        continue;
                    if (p >= g.off[u + 1] || g.adj[p] != b || g.w[p] != EW[k])
                        bad++;
                    p++;
                }
            bad += p != g.off[u + 1];
            for (size_t q = g.off[u]; q < g.off[u + 1]; q++)
                h += (long long)(q - g.off[u] + 1) * (g.adj[q] + 1);
        }
        entries += (long long)g.m;
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  graph_build: 100 random graphs, %lld entries of adj, checksum %lld\n", entries, h);
}

/* ---- 25.2 */
static void test_bfs(void) {
    int eu[17], ev[17], m = 0;              /* a 3 x 4 grid of cells, numbered row by row */
    for (int y = 0; y < 3; y++)
        for (int x = 0; x < 4; x++) {
            if (x + 1 < 4) {
                eu[m] = 4 * y + x;
                ev[m++] = 4 * y + x + 1;
            }
            if (y + 1 < 3) {
                eu[m] = 4 * y + x;
                ev[m++] = 4 * y + x + 4;
            }
        }
    Graph g;
    CHECK_INT(graph_build(&g, 12, (size_t)m, eu, ev, NULL, 1), 0);
    int dist[12], parent[12], path[12];
    fill(dist, 12, -1);
    fill(parent, 12, -1);
    CHECK_INT(bfs(&g, 0, dist, parent), 12);
    for (int v = 0; v < 12; v++)
        CHECK_INT(dist[v], v / 4 + v % 4);  /* the grid distance */
    CHECK_INT(parent[0], -1);
    size_t k = path_to(parent, 0, 11, path);
    CHECK_INT(k, 6);
    CHECK(path[0] == 0 && path[5] == 11);
    for (size_t i = 1; i < k; i++)
        CHECK(has_edge(&g, path[i - 1], path[i]));
    CHECK_INT(path_to(parent, 0, 0, path), 1);
    graph_free(&g);
    int du[] = {0, 1, 3}, dv[] = {1, 2, 0};     /* directed: 3 reaches 0, but 0 does not reach 3 */
    CHECK_INT(graph_build(&g, 4, 3, du, dv, NULL, 0), 0);
    fill(parent, 12, -1);
    CHECK_INT(bfs(&g, 0, dist, parent), 3);
    CHECK(dist[3] == -1 && parent[3] == -1);
    CHECK_INT(path_to(parent, 0, 3, path), 0);
    graph_free(&g);

    rng_seed(252);                          /* against shortest distances found by relaxing every edge */
    long long reached = 0, sumd = 0, sump = 0;
    int bad = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m);
        int s = (int)rng_below(n);
        graph_build(&g, n, m, EU, EV, NULL, t % 2);
        int d[MAXN], par[MAXN], ref[MAXN];
        fill(d, MAXN, -1);
        fill(par, MAXN, -1);
        long r = bfs(&g, s, d, par);
        for (size_t v = 0; v < n; v++)
            ref[v] = -1;
        ref[s] = 0;
        for (size_t round = 0; round < n; round++)
            for (size_t u = 0; u < n; u++)
                for (size_t p = g.off[u]; p < g.off[u + 1] && ref[u] >= 0; p++)
                    if (ref[g.adj[p]] < 0 || ref[u] + 1 < ref[g.adj[p]])
                        ref[g.adj[p]] = ref[u] + 1;
        long cnt = 0;
        for (size_t v = 0; v < n; v++) {
            bad += d[v] != ref[v];
            if (d[v] < 0)
                continue;
            cnt++;
            sumd += d[v];
            sump += par[v] + 1;
            if ((int)v != s)                /* the parent is one edge closer, and joined to v */
                bad += par[v] < 0 || d[par[v]] + 1 != d[v] || !has_edge(&g, par[v], (int)v);
        }
        bad += r != cnt || par[s] != -1;
        reached += r;
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  bfs: 100 random graphs, %lld vertices reached; sum of dist %lld, of parent+1 %lld\n",
           reached, sumd, sump);
}

/* ---- 25.3 */
static long ref_cnt;
static void ref_dfs(const Graph *g, int u, int *order, int *parent) {      /* the recursive version */
    order[ref_cnt++] = u;
    for (size_t p = g->off[u]; p < g->off[u + 1]; p++) {
        int v = g->adj[p];
        if (parent[v] == -2) {              /* -2: not visited */
            parent[v] = u;
            ref_dfs(g, v, order, parent);
        }
    }
}

static void test_dfs(void) {
    int eu[] = {0, 0, 1, 2, 3}, ev[] = {1, 2, 3, 3, 0};
    Graph g;
    graph_build(&g, 5, 5, eu, ev, NULL, 0);
    int order[5], parent[5];
    fill(order, 5, -1);
    fill(parent, 5, -1);
    CHECK_INT(dfs(&g, 0, order, parent), 4);
    int want[] = {0, 1, 3, 2};              /* 0, down to 1, to 3; back to 0, then 2 (3 is visited) */
    for (int i = 0; i < 4; i++)
        CHECK_INT(order[i], want[i]);
    CHECK(parent[0] == -1 && parent[1] == 0 && parent[3] == 1 && parent[2] == 0 && parent[4] == -1);
    graph_free(&g);

    rng_seed(253);                          /* against the recursive version */
    long long visited = 0, h = 0;
    int bad = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m);
        int s = (int)rng_below(n);
        graph_build(&g, n, m, EU, EV, NULL, t % 2);
        int ord[MAXN], par[MAXN], rord[MAXN], rpar[MAXN];
        fill(ord, MAXN, -1);
        fill(par, MAXN, -1);
        long c = dfs(&g, s, ord, par);
        for (size_t v = 0; v < n; v++)
            rpar[v] = -2;
        rpar[s] = -1;
        ref_cnt = 0;
        ref_dfs(&g, s, rord, rpar);
        bad += c != ref_cnt;
        for (long i = 0; i < c && i < ref_cnt; i++) {
            bad += ord[i] != rord[i];
            h += (i + 1) * (ord[i] + 1);
        }
        for (size_t v = 0; v < n; v++)
            bad += par[v] != (rpar[v] == -2 ? -1 : rpar[v]);
        visited += c;
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  dfs: 100 random graphs, %lld vertices visited, checksum of the orders %lld\n", visited, h);

    enum { LONG = 200000 };                 /* a path of 200000 vertices: too deep for most recursions */
    static int pu[LONG], pv[LONG], po[LONG], pp[LONG];
    for (int k = 0; k + 1 < LONG; k++) {
        pu[k] = k;
        pv[k] = k + 1;
    }
    CHECK_INT(graph_build(&g, LONG, LONG - 1, pu, pv, NULL, 1), 0);
    CHECK_INT(dfs(&g, 0, po, pp), LONG);
    CHECK(po[LONG - 1] == LONG - 1 && pp[LONG - 1] == LONG - 2);
    graph_free(&g);
}

/* ---- 25.4 and 25.5 */
/* every vertex of the order comes after all its predecessors, and every vertex left out has a predecessor that is
 * also left out (so no more could be added): 1 if both hold */
static int order_ok(const Graph *g, const int *order, long len) {
    int pos[MAXN];
    for (size_t v = 0; v < g->n; v++)
        pos[v] = -1;
    for (long i = 0; i < len; i++) {
        if (pos[order[i]] >= 0)
            return 0;                       /* a repeat */
        pos[order[i]] = (int)i;
    }
    int blocked[MAXN] = {0};
    for (size_t u = 0; u < g->n; u++)
        for (size_t p = g->off[u]; p < g->off[u + 1]; p++) {
            int v = g->adj[p];
            if (pos[v] >= 0 && (pos[u] < 0 || pos[u] >= pos[v]))
                return 0;
            if (pos[v] < 0 && pos[u] < 0)
                blocked[v] = 1;
        }
    for (size_t v = 0; v < g->n; v++)
        if (pos[v] < 0 && !blocked[v])
            return 0;
    return 1;
}

/* a cycle of g: k >= 1 distinct vertices, none done, with the edges cyc[i] -> cyc[i + 1] and cyc[k-1] -> cyc[0] */
static int cycle_ok(const Graph *g, const unsigned char *done, const int *cyc, long k) {
    if (k < 1)
        return 0;
    unsigned char seen[MAXN] = {0};
    for (long i = 0; i < k; i++) {
        if (seen[cyc[i]] || done[cyc[i]] || !has_edge(g, cyc[i], cyc[(i + 1) % k]))
            return 0;
        seen[cyc[i]] = 1;
    }
    return 1;
}

static void topo_and_cycle(const Graph *g, int *order, long *len, int *cyc, long *k) {
    unsigned char done[MAXN] = {0};
    Graph gt;
    *len = topo_kahn(g, order);
    for (long i = 0; i < *len; i++)
        done[order[i]] = 1;
    graph_transpose(g, &gt);
    *k = find_cycle(&gt, done, cyc);
    if (*k > 0 && !cycle_ok(g, done, cyc, *k))
        *k = -100;                          /* not a cycle: counted as wrong below */
    graph_free(&gt);
}

static void test_topo(void) {
    int eu[] = {0, 1, 2, 2, 4}, ev[] = {1, 2, 0, 3, 3};    /* 0 -> 1 -> 2 -> 0 is a cycle; 4 -> 3 */
    Graph g;
    graph_build(&g, 5, 5, eu, ev, NULL, 0);
    int order[MAXN], cyc[MAXN];
    long len, k;
    topo_and_cycle(&g, order, &len, cyc, &k);
    CHECK_INT(len, 1);
    CHECK_INT(order[0], 4);                 /* 3 waits for 2 as well, which never comes */
    CHECK_INT(k, 3);
    CHECK(cyc[0] == 1 && cyc[1] == 2 && cyc[2] == 0);  /* the walk 0, 2, 1 turned round */
    graph_free(&g);
    int lu[] = {0, 1}, lv[] = {1, 1};       /* a loop 1 -> 1 is a cycle of one vertex */
    graph_build(&g, 2, 2, lu, lv, NULL, 0);
    topo_and_cycle(&g, order, &len, cyc, &k);
    CHECK(len == 1 && order[0] == 0 && k == 1 && cyc[0] == 1);
    graph_free(&g);
    int au[] = {3, 3, 1, 0, 2}, av[] = {1, 0, 2, 2, 4};     /* no cycle */
    graph_build(&g, 5, 5, au, av, NULL, 0);
    topo_and_cycle(&g, order, &len, cyc, &k);
    int want[] = {3, 1, 0, 2, 4};
    CHECK_INT(len, 5);
    for (int i = 0; i < 5; i++)
        CHECK_INT(order[i], want[i]);
    CHECK_INT(k, 0);
    graph_free(&g);

    rng_seed(254);                          /* random graphs with no cycle: every edge goes up a random ranking */
    long long total = 0, h = 0;
    int bad = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m);
        int rank[MAXN];
        for (size_t v = 0; v < n; v++)
            rank[v] = (int)v;
        for (size_t i = n - 1; i > 0; i--) {   /* Fisher-Yates */
            size_t j = rng_below(i + 1);
            int x = rank[i];
            rank[i] = rank[j];
            rank[j] = x;
        }
        size_t mm = 0;
        for (size_t e = 0; e < m; e++)
            if (EU[e] != EV[e]) {           /* each edge from the lower rank to the higher */
                int lo = rank[EU[e]] < rank[EV[e]] ? EU[e] : EV[e], hi = EU[e] + EV[e] - lo;
                EU[mm] = lo;
                EV[mm++] = hi;
            }
        graph_build(&g, n, mm, EU, EV, NULL, 0);
        topo_and_cycle(&g, order, &len, cyc, &k);
        bad += len != (long)n || !order_ok(&g, order, len) || k != 0;
        for (long i = 0; i < len; i++)
            h += (i + 1) * (order[i] + 1);
        total += len;
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  topo_kahn: 100 random graphs, no cycle, %lld vertices ordered, checksum %lld\n", total, h);

    rng_seed(255);                          /* random graphs, most with a cycle */
    long long ordered = 0, cycles = 0, cyclen = 0;
    h = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m);
        graph_build(&g, n, m, EU, EV, NULL, 0);
        topo_and_cycle(&g, order, &len, cyc, &k);
        bad += !order_ok(&g, order, len) || (len < (long)n) != (k > 0);
        for (long i = 0; i < len; i++)
            h += (i + 1) * (order[i] + 1);
        for (long i = 0; i < k; i++)
            h += 1000 * (i + 1) * (cyc[i] + 1);
        ordered += len;
        cycles += k > 0;
        cyclen += k > 0 ? k : 0;
        graph_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  topo_kahn, find_cycle: 100 random graphs, %lld vertices ordered, %lld cycles found\n"
           "  (%lld vertices in all), checksum %lld\n", ordered, cycles, cyclen, h);
}

int main(void) {
    test_build();
    test_bfs();
    test_dfs();
    test_topo();
    CHECK_INT(heap_now, 0);                 /* everything allocated was freed */
    return report("test_graph");
}
