/* bench_paths.c: shortest paths used and measured (Session 26): the quickest route across the town of
 * data/town.txt by Dijkstra's algorithm, against the route of fewest roads by breadth-first search; Dijkstra's
 * algorithm against the Bellman-Ford algorithm on large road grids; and a negative cycle, an arbitrage, in the
 * exchange rates of data/rates.txt. */
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "paths.h"

/* a step not written yet stops the benchmark: 0 -> 1 (weight 2) for dijkstra; with 1 -> 0 (weight -3) as well, a
 * negative cycle for bellman_ford and neg_cycle */
static int probe(void) {
    int eu[] = {0, 1}, ev[] = {1, 0}, ew[] = {2, -3}, p[2], c[2], x = -1;
    long long d[2];
    Graph g;
    const char *step = NULL;
    if (graph_build(&g, 2, 1, eu, ev, ew, 0) != 0 || g.off[1] != 1)
        step = "graph_build (step 25.1)";
    else if (dijkstra(&g, 0, d, p) != 2 || d[1] != 2)
        step = "dijkstra (step 26.1)";
    graph_free(&g);
    if (step == NULL) {
        graph_build(&g, 2, 2, eu, ev, ew, 0);
        if (bellman_ford(&g, 0, d, p, &x) != 2 || x < 0)
            step = "bellman_ford (step 26.2)";
        else if (neg_cycle(p, 2, x, c) != 2)
            step = "neg_cycle (step 26.3)";
        graph_free(&g);
    }
    if (step != NULL)
        printf("bench_paths: %s is not written yet\n", step);
    return step == NULL;
}

/* the weight of the lightest edge u -> v (there is one) */
static long long edge_w(const Graph *g, int u, int v) {
    long long best = DIST_INF;
    for (size_t p = g->off[u]; p < g->off[u + 1]; p++)
        if (g->adj[p] == v && g->w[p] < best)
            best = g->w[p];
    return best;
}

/* ---- the town ---- */
#define TMAX 1024
static int side;

/* a route on the grid of junctions as moves: R right, L left, D down, U up */
static void moves(const int *path, size_t k, char *out) {
    for (size_t i = 0; i + 1 < k; i++) {
        int d = path[i + 1] - path[i];
        out[i] = d == 1 ? 'R' : d == -1 ? 'L' : d == side ? 'D' : 'U';
    }
    out[k > 0 ? k - 1 : 0] = '\0';
}

static void run_town(void) {
    FILE *f = fopen("../data/town.txt", "r");
    int n, m;
    if (f == NULL || fscanf(f, "%d %d", &n, &m) != 2 || n > TMAX || m > 2 * TMAX) {
        printf("cannot read ../data/town.txt\n");
        if (f != NULL)
            fclose(f);
        return;
    }
    static int eu[2 * TMAX], ev[2 * TMAX], ew[2 * TMAX];
    for (int k = 0; k < m; k++)
        if (fscanf(f, "%d %d %d", &eu[k], &ev[k], &ew[k]) != 3)
            m = k;
    fclose(f);
    for (side = 1; side * side < n; side++)
        ;
    Graph g;
    graph_build(&g, (size_t)n, (size_t)m, eu, ev, ew, 1);
    static long long dist[TMAX], bdist[TMAX];
    static int parent[TMAX], hops[TMAX], hpar[TMAX], path[TMAX], bpar[TMAX];
    static char mv[TMAX];
    int t = n - 1, x;
    long pops = dijkstra(&g, 0, dist, parent);
    size_t k = path_to(parent, 0, t, path);
    printf("../data/town.txt: %d junctions (a %d x %d grid), %d two-way roads, 1 to 9 minutes\n", n, side, side,
           m);
    printf("Dijkstra from 0: %ld items popped, %d junctions settled and %ld stale items skipped\n", pops, n,
           pops - n);
    moves(path, k, mv);
    printf("a route is written as its moves: R right, L left, D down, U up\n");
    printf("the quickest route to junction %d: %lld minutes over %zu roads:\n  %s\n", t, dist[t], k - 1, mv);
    bfs(&g, 0, hops, hpar);
    size_t kh = path_to(hpar, 0, t, path);
    long long minutes = 0;
    for (size_t i = 0; i + 1 < kh; i++)
        minutes += edge_w(&g, path[i], path[i + 1]);
    moves(path, kh, mv);
    printf("the route of fewest roads (breadth-first search): %zu roads, but %lld minutes:\n  %s\n", kh - 1,
           minutes, mv);
    long rounds = bellman_ford(&g, 0, bdist, bpar, &x);
    int same = x == -1;
    for (int v = 0; v < n; v++)
        same &= bdist[v] == dist[v];
    printf("Bellman-Ford from 0: %s %d distances, in %ld rounds (the last changed nothing)\n",
           same ? "the same" : "DIFFERENT", n, rounds);
    graph_free(&g);
}

/* ---- road grids ---- */
static Graph G;
static int S;
static long long *DD;
static int *PP;

static void run_dijkstra(void *a) {
    (void)a;
    dijkstra(&G, S, DD, PP);
}

static void run_bf(void *a) {
    int x;
    (void)a;
    bellman_ford(&G, S, DD, PP, &x);
}

/* a side x side grid of junctions numbered row by row, with a two-way road of 1 to 9 minutes between each two side
 * by side: the same random numbers, in the same order, as road_grid in bench_paths.py */
static void road_grid(int sd) {
    size_t n = (size_t)sd * (size_t)sd, m = 0;
    int *eu = cmalloc(2 * n * sizeof *eu), *ev = cmalloc(2 * n * sizeof *ev), *ew = cmalloc(2 * n * sizeof *ew);
    rng_seed(264);
    for (int y = 0; y < sd; y++)
        for (int x = 0; x < sd; x++) {
            int u = y * sd + x;
            if (x + 1 < sd) {
                eu[m] = u;
                ev[m] = u + 1;
                ew[m++] = 1 + (int)rng_below(9);
            }
            if (y + 1 < sd) {
                eu[m] = u;
                ev[m] = u + sd;
                ew[m++] = 1 + (int)rng_below(9);
            }
        }
    graph_build(&G, n, m, eu, ev, ew, 1);
    cfree(eu);
    cfree(ev);
    cfree(ew);
}

static void run_grids(void) {
    enum { MAXSIDE = 800 };
    DD = cmalloc((size_t)MAXSIDE * MAXSIDE * sizeof *DD);
    PP = cmalloc((size_t)MAXSIDE * MAXSIDE * sizeof *PP);
    printf("\nside x side road grids, 1 to 9 minutes a road; both algorithms start at the centre;\n"
           "times: median of 3 runs; ratio: the time of Bellman-Ford over that of Dijkstra\n");
    printf("%6s %9s %9s %12s %9s %9s %8s %7s\n", "side", "junctions", "roads", "Dijkstra ms", "pops", "B-F ms",
           "rounds", "ratio");
    int x;
    for (int sd = 100; sd <= MAXSIDE; sd *= 2) {
        road_grid(sd);
        S = (sd / 2) * sd + sd / 2;
        double td = best_of(3, run_dijkstra, NULL), tb = best_of(3, run_bf, NULL);
        long pops = dijkstra(&G, S, DD, PP), rounds = bellman_ford(&G, S, DD, PP, &x);
        printf("%6d %9zu %9zu %12.1f %9ld %9.1f %8ld %7.1f\n", sd, G.n, G.m / 2, 1e3 * td, pops, 1e3 * tb,
               rounds, tb / td);
        graph_free(&G);
    }
    int sd = 400;
    road_grid(sd);
    printf("Bellman-Ford on the %d x %d grid, by the junction it starts from:\n", sd, sd);
    int from[] = {0, (sd / 2) * sd + sd / 2, sd * sd - 1};
    const char *name[] = {"top left", "centre", "bottom right"};
    for (int i = 0; i < 3; i++) {
        S = from[i];
        double tb = best_of(3, run_bf, NULL);
        printf("  %-12s %4ld rounds %7.1f ms\n", name[i], bellman_ford(&G, S, DD, PP, &x), 1e3 * tb);
    }
    graph_free(&G);
    cfree(DD);
    cfree(PP);
}

/* ---- exchange rates ---- */
#define NCUR 16
#define NRATE (NCUR * NCUR)
static char cur[NCUR][8];
static int ncur;

static int currency(const char *name) {         /* the number of a name, in the order of first appearance */
    for (int i = 0; i < ncur; i++)
        if (strcmp(cur[i], name) == 0)
            return i;
    snprintf(cur[ncur], sizeof cur[ncur], "%s", name);
    return ncur++;
}

/* the weight of a rate: -ln(rate) in millionths, rounded to the nearest whole number; changing money round a cycle
 * gains when the product of its rates is more than 1, that is, when the sum of their weights is negative */
static int weight(double rate) {
    return (int)floor(-1e6 * log(rate) + 0.5);
}

static void run_rates(void) {
    FILE *f = fopen("../data/rates.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/rates.txt\n");
        return;
    }
    static int eu[NRATE], ev[NRATE], ew[NRATE];
    static double rate[NRATE];
    char a[8], b[8];
    int m = 0, inr_jpy = -1;
    while (m < NRATE && ncur < NCUR - 1 && fscanf(f, "%7s %7s %lf", a, b, &rate[m]) == 3) {
        eu[m] = currency(a);
        ev[m] = currency(b);
        ew[m] = weight(rate[m]);
        if (strcmp(a, "INR") == 0 && strcmp(b, "JPY") == 0)
            inr_jpy = m;
        m++;
    }
    fclose(f);
    printf("\n../data/rates.txt: %d currencies, %d rates, each weighted -ln(rate) in millionths\n", ncur, m);
    long long dist[NCUR];
    int parent[NCUR], cyc[NCUR], x;
    for (int fixed = 0; fixed <= 1; fixed++) {
        if (fixed) {                            /* the quote put right: 0.6% less */
            rate[inr_jpy] /= 1.006;
            ew[inr_jpy] = weight(rate[inr_jpy]);
        }
        Graph g;
        graph_build(&g, (size_t)ncur, (size_t)m, eu, ev, ew, 0);
        long rounds = bellman_ford(&g, 0, dist, parent, &x);
        if (!fixed && x >= 0) {
            long k = neg_cycle(parent, (size_t)ncur, x, cyc);
            double prod = 1;
            long long sum = 0;
            printf("Bellman-Ford from %s: round %ld still lowered %s; the negative cycle found:\n  ", cur[0],
                   rounds, cur[x]);
            for (long i = 0; i < k; i++) {
                int u = cyc[i], v = cyc[(i + 1) % k];
                for (int e = 0; e < m; e++)
                    if (eu[e] == u && ev[e] == v) {
                        printf("%s -> ", cur[u]);
                        prod *= rate[e];
                        sum += ew[e];
                    }
            }
            printf("%s: weights %lld in all, product of the rates %.6f\n", cur[cyc[0]], sum, prod);
            printf("  1000 %s changed round it comes back as %.2f %s\n", cur[cyc[0]], 1000 * prod, cur[cyc[0]]);
        } else {
            printf("with the INR -> JPY quote put right (%.6g): %s; %ld rounds\n", rate[inr_jpy],
                   x < 0 ? "no negative cycle" : "STILL A NEGATIVE CYCLE", rounds);
        }
        graph_free(&g);
    }
}

int main(void) {
    if (!probe())
        return 1;
    run_town();
    run_grids();
    run_rates();
    return 0;
}
