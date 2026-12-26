/* bench_mst.c: minimum spanning trees used and measured (Session 27): the cheapest network of roads that joins
 * every junction of the town of data/town.txt, by Kruskal's and by Prim's algorithm, set beside Dijkstra's tree of
 * quickest routes; both algorithms timed on large road grids, with the share of Kruskal's time spent sorting; and the
 * points of data/points.txt put into clusters by stopping Kruskal's algorithm at five trees. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "dsu.h"
#include "heap.h"
#include "paths.h"
#include "mst.h"

/* a step not written yet stops the benchmark: the triangle 0 - 1 - 2 with weights 1, 2, 3 */
static int probe(void) {
    int eu[] = {0, 1, 0}, ev[] = {1, 2, 2}, ew[] = {1, 2, 3}, tree[3], parent[3], key[3];
    long long total = 0;
    const char *step = NULL;
    Graph g;
    if (graph_build(&g, 3, 3, eu, ev, ew, 1) != 0 || g.off[3] != 6)
        step = "graph_build (step 25.1)";
    else if (kruskal(3, 3, eu, ev, ew, 1, tree, &total) != 2 || total != 3)
        step = "kruskal (step 27.1)";
    else if (prim(&g, 0, parent, key, &total) != 3 || total != 3)
        step = "prim (step 27.2)";
    graph_free(&g);
    if (step != NULL)
        printf("bench_mst: %s is not written yet\n", step);
    return step == NULL;
}

/* ---- the town ---- */
#define TMAX 1024

static void run_town(void) {
    FILE *f = fopen("../data/town.txt", "r");
    int n, m;
    if (f == NULL || fscanf(f, "%d %d", &n, &m) != 2 || n > TMAX || m > 2 * TMAX) {
        printf("cannot read ../data/town.txt\n");
        if (f != NULL)
            fclose(f);
        return;
    }
    static int eu[2 * TMAX], ev[2 * TMAX], ew[2 * TMAX], tree[2 * TMAX], parent[TMAX], key[TMAX], dpar[TMAX],
        path[TMAX];
    static long long dist[TMAX];
    long long all = 0;
    for (int k = 0; k < m; k++) {
        if (fscanf(f, "%d %d %d", &eu[k], &ev[k], &ew[k]) != 3) {
            m = k;
            break;
        }
        all += ew[k];
    }
    fclose(f);
    printf("../data/town.txt: %d junctions, %d two-way roads, %lld minutes of road in all\n", n, m, all);
    long long kt, pt, dt = 0;
    long kept = kruskal((size_t)n, (size_t)m, eu, ev, ew, 1, tree, &kt);
    printf("Kruskal: %ld roads kept, %lld minutes in all: the least that joins every junction\n", kept, kt);
    Graph g;
    graph_build(&g, (size_t)n, (size_t)m, eu, ev, ew, 1);
    long joined = prim(&g, 0, parent, key, &pt);
    int shared = 0;                         /* roads in both trees */
    for (long i = 0; i < kept; i++) {
        int u = eu[tree[i]], v = ev[tree[i]];
        shared += parent[v] == u || parent[u] == v;
    }
    printf("Prim from 0: %ld junctions, %lld minutes; %d of the %ld roads are in both trees\n", joined, pt,
           shared, kept);
    dijkstra(&g, 0, dist, dpar);
    for (int v = 0; v < n; v++)
        if (dpar[v] >= 0)
            dt += dist[v] - dist[dpar[v]];  /* the minutes of the road from its parent */
    printf("Dijkstra's tree of quickest routes from 0: %d roads, %lld minutes in all\n", n - 1, dt);
    int t = n - 1;
    size_t k = path_to(parent, 0, t, path);
    long long along = 0;
    for (size_t i = 1; i < k; i++)
        along += key[path[i]];
    printf("from 0 to %d: %lld minutes by the quickest route, %lld along the tree (%zu roads)\n", t, dist[t],
           along, k - 1);
    graph_free(&g);
}

/* ---- road grids ---- */
static size_t N, M;
static int *EU, *EV, *EW, *TREE, *PAR, *KEY;
static Graph G;
static Item *SORTED;

static void run_kruskal(void *a) {
    long long total;
    (void)a;
    kruskal(N, M, EU, EV, EW, 1, TREE, &total);
}

static void run_prim(void *a) {
    long long total;
    (void)a;
    prim(&G, 0, PAR, KEY, &total);
}

static int item_cmp(const void *a, const void *b) {
    const Item *x = a, *y = b;
    if (x->pri != y->pri)
        return x->pri < y->pri ? -1 : 1;
    return (x->val > y->val) - (x->val < y->val);
}

static void run_sort(void *a) {             /* the sort that kruskal does first, alone */
    (void)a;
    for (size_t k = 0; k < M; k++)
        SORTED[k] = (Item){EW[k], (long long)k};
    qsort(SORTED, M, sizeof *SORTED, item_cmp);
}

/* a side x side grid of junctions with a two-way road of 1 to 99 metres between each two side by side: the same
 * random numbers, in the same order, as road_grid in bench_mst.py */
static void road_grid(int sd) {
    N = (size_t)sd * (size_t)sd;
    M = 0;
    rng_seed(277);
    for (int y = 0; y < sd; y++)
        for (int x = 0; x < sd; x++) {
            int u = y * sd + x;
            if (x + 1 < sd) {
                EU[M] = u;
                EV[M] = u + 1;
                EW[M++] = 1 + (int)rng_below(99);
            }
            if (y + 1 < sd) {
                EU[M] = u;
                EV[M] = u + sd;
                EW[M++] = 1 + (int)rng_below(99);
            }
        }
}

static void run_grids(void) {
    enum { MAXSIDE = 1000 };
    size_t cells = (size_t)MAXSIDE * MAXSIDE;
    EU = cmalloc(2 * cells * sizeof *EU);
    EV = cmalloc(2 * cells * sizeof *EV);
    EW = cmalloc(2 * cells * sizeof *EW);
    TREE = cmalloc(cells * sizeof *TREE);
    PAR = cmalloc(cells * sizeof *PAR);
    KEY = cmalloc(cells * sizeof *KEY);
    SORTED = cmalloc(2 * cells * sizeof *SORTED);
    printf("\nside x side road grids, roads of 1 to 99 metres; times: median of 3 runs; sort: the\n"
           "part of Kruskal's time spent sorting the roads\n");
    printf("%6s %9s %9s %11s %8s %8s %12s\n", "side", "junctions", "roads", "Kruskal ms", "sort", "Prim ms",
           "metres");
    for (int sd = 125; sd <= MAXSIDE; sd *= 2) {
        road_grid(sd);
        graph_build(&G, N, M, EU, EV, EW, 1);
        double tk = best_of(3, run_kruskal, NULL), ts = best_of(3, run_sort, NULL), tp = best_of(3, run_prim, NULL);
        long long kt, pt;
        kruskal(N, M, EU, EV, EW, 1, TREE, &kt);
        prim(&G, 0, PAR, KEY, &pt);
        printf("%6d %9zu %9zu %11.1f %7.0f%% %8.1f %12lld%s\n", sd, N, M, 1e3 * tk, 100 * ts / tk, 1e3 * tp, kt,
               kt == pt ? "" : " DIFFERENT");
        graph_free(&G);
    }
    cfree(EU);
    cfree(EV);
    cfree(EW);
    cfree(TREE);
    cfree(PAR);
    cfree(KEY);
    cfree(SORTED);
}

/* ---- clusters ---- */
#define PMAX 512
#define CLUSTERS 5

static void run_points(void) {
    FILE *f = fopen("../data/points.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/points.txt\n");
        return;
    }
    static int px[PMAX], py[PMAX];
    int n = 0;
    while (n < PMAX && fscanf(f, "%d %d", &px[n], &py[n]) == 2)
        n++;
    fclose(f);
    size_t m = (size_t)n * (size_t)(n - 1) / 2, e = 0;
    int *eu = cmalloc(m * sizeof *eu), *ev = cmalloc(m * sizeof *ev), *ew = cmalloc(m * sizeof *ew);
    int *tree = cmalloc((size_t)n * sizeof *tree), *full = cmalloc((size_t)n * sizeof *full);
    for (int i = 0; i < n; i++)             /* every pair, weighted by its squared distance */
        for (int j = i + 1; j < n; j++) {
            eu[e] = i;
            ev[e] = j;
            ew[e++] = (px[i] - px[j]) * (px[i] - px[j]) + (py[i] - py[j]) * (py[i] - py[j]);
        }
    long long total;
    long kf = kruskal((size_t)n, m, eu, ev, ew, 1, full, &total);
    long kk = kruskal((size_t)n, m, eu, ev, ew, CLUSTERS, tree, &total);
    printf("\n../data/points.txt: %d points, %zu pairs, each weighted by its squared distance\n", n, m);
    printf("Kruskal stopped at %d trees keeps %ld edges; the longest kept is %.1f long\n", CLUSTERS, kk,
           sqrt(ew[full[kk - 1]]));
    printf("the %ld edges of the full tree left out: ", kf - kk);
    for (long i = kk; i < kf; i++)
        printf("%.1f%s", sqrt(ew[full[i]]), i + 1 < kf ? ", " : "\n");
    DSU d;
    dsu_init(&d, (size_t)n, 1, 1);
    for (long i = 0; i < kk; i++)
        dsu_union(&d, (size_t)eu[tree[i]], (size_t)ev[tree[i]]);
    int root[CLUSTERS], size[CLUSTERS] = {0}, c = 0;
    long sx[CLUSTERS] = {0}, sy[CLUSTERS] = {0};
    for (int i = 0; i < n; i++) {           /* the clusters in the order of their first point */
        int r = (int)dsu_find(&d, (size_t)i), j = 0;
        while (j < c && root[j] != r)
            j++;
        if (j == c)
            root[c++] = r;
        size[j]++;
        sx[j] += px[i];
        sy[j] += py[i];
    }
    printf("the %d clusters (points, centre):", c);
    for (int j = 0; j < c; j++)
        printf("%s%d at (%ld, %ld)", j % 3 == 0 ? "\n  " : "; ", size[j], sx[j] / size[j], sy[j] / size[j]);
    printf("\n");
    dsu_free(&d);
    cfree(eu);
    cfree(ev);
    cfree(ew);
    cfree(tree);
    cfree(full);
}

int main(void) {
    if (!probe())
        return 1;
    run_town();
    run_grids();
    run_points();
    return 0;
}
