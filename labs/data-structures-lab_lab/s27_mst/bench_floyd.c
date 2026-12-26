/* bench_floyd.c: all shortest paths used and measured (Session 27, an extension): every quickest route of the town
 * of data/town.txt by the Floyd-Warshall algorithm, checked against Dijkstra's algorithm run from every junction,
 * with the two junctions farthest apart and the junction from which every other is quickest to reach; then
 * Floyd-Warshall against Dijkstra from every vertex on sparse road grids and on dense graphs. */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "paths.h"
#include "floyd.h"

/* a step not written yet stops the benchmark: 0 -> 1 (weight 2), 1 -> 2 (weight 3), and 0 -> 2 (weight 9) */
static int probe(void) {
    int eu[] = {0, 1, 0}, ev[] = {1, 2, 2}, ew[] = {2, 3, 9}, next[9], path[3];
    long long d[9];
    const char *step = NULL;
    Graph g;
    if (graph_build(&g, 3, 3, eu, ev, ew, 0) != 0 || g.off[1] != 2)
        step = "graph_build (step 25.1)";
    else if (dijkstra(&g, 0, d, next) != 4 || d[2] != 5)    /* (9, 2) is popped stale */
        step = "dijkstra (step 26.1)";
    else if (fw_init(&g, d, next) != 0 || floyd(3, d, next) != 0 || d[2] != 5)
        step = "floyd (step 27.5)";
    else if (fw_path(3, next, 0, 2, path) != 3)
        step = "fw_path (step 27.6)";
    graph_free(&g);
    if (step != NULL)
        printf("bench_floyd: %s is not written yet\n", step);
    return step == NULL;
}

/* the graph timed, and the matrices of Floyd-Warshall and of Dijkstra from every vertex (row s: from s) */
static Graph G;
static long long *D, *DD;
static int *NEXT, *PP;

static void run_floyd(void *a) {
    (void)a;
    fw_init(&G, D, NEXT);
    floyd(G.n, D, NEXT);
}

static void run_dijkstra_all(void *a) {
    (void)a;
    for (size_t s = 0; s < G.n; s++)
        dijkstra(&G, (int)s, DD + s * G.n, PP + s * G.n);
}

static int same_distances(void) {           /* DIST_INF and FW_INF are both LLONG_MAX */
    return memcmp(D, DD, G.n * G.n * sizeof *D) == 0;
}

static void alloc_all(size_t n) {
    D = cmalloc(n * n * sizeof *D);
    DD = cmalloc(n * n * sizeof *DD);
    NEXT = cmalloc(n * n * sizeof *NEXT);
    PP = cmalloc(n * n * sizeof *PP);
}

static void free_all(void) {
    cfree(D);
    cfree(DD);
    cfree(NEXT);
    cfree(PP);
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
    static int eu[2 * TMAX], ev[2 * TMAX], ew[2 * TMAX], path[TMAX];
    for (int k = 0; k < m; k++)
        if (fscanf(f, "%d %d %d", &eu[k], &ev[k], &ew[k]) != 3)
            m = k;
    fclose(f);
    int side = 1;
    while (side * side < n)
        side++;
    graph_build(&G, (size_t)n, (size_t)m, eu, ev, ew, 1);
    alloc_all((size_t)n);
    double tf = best_of(3, run_floyd, NULL), td = best_of(3, run_dijkstra_all, NULL);
    run_floyd(NULL);
    run_dijkstra_all(NULL);
    printf("../data/town.txt: %d junctions (a %d x %d grid), %d two-way roads\n", n, side, side, m);
    printf("Floyd-Warshall: all %d x %d quickest times in %.1f ms;\n"
           "  Dijkstra from each junction: %.1f ms; %s times\n", n, n, 1e3 * tf, 1e3 * td,
           same_distances() ? "the same" : "DIFFERENT");
    int a = 0, b = 0, c = 0;
    long long best = FW_INF, far0 = 0;
    for (int i = 0; i < n; i++) {
        long long far = 0;                  /* the eccentricity of i: its longest quickest time */
        for (int j = 0; j < n; j++) {
            long long x = D[(size_t)i * n + j];
            if (x > far)
                far = x;
            if (x > D[(size_t)a * n + b])
                a = i, b = j;
        }
        if (far < best)
            best = far, c = i;
        if (i == 0)
            far0 = far;
    }
    size_t k = fw_path((size_t)n, NEXT, a, b, path);
    printf("the two junctions farthest apart: %d (row %d, column %d) and %d (row %d, column %d),\n"
           "  %lld minutes by the quickest route, over %zu roads\n", a, a / side, a % side, b, b / side, b % side,
           D[(size_t)a * n + b], k - 1);
    long long sum = 0;
    for (int j = 0; j < n; j++)
        sum += D[(size_t)c * n + j];
    printf("the centre: junction %d (row %d, column %d), from which every junction is within %lld\n"
           "  minutes (%.1f on average); from junction 0, a corner, the farthest takes %lld\n", c, c / side,
           c % side, best, (double)sum / (n - 1), far0);
    free_all();
    graph_free(&G);
}

/* ---- grids and dense graphs ---- */
#define REPS 3

/* a side x side road grid, 1 to 9 minutes a road, numbered row by row, as road_grid in bench_floyd.py */
static void road_grid(int sd) {
    size_t n = (size_t)sd * (size_t)sd, m = 0;
    int *eu = cmalloc(2 * n * sizeof *eu), *ev = cmalloc(2 * n * sizeof *ev), *ew = cmalloc(2 * n * sizeof *ew);
    rng_seed(278);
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

/* n vertices with an edge i -> j of weight 1 to 999 for every pair i != j, as dense in bench_floyd.py */
static void dense(int n) {
    size_t m = 0, mm = (size_t)n * (size_t)(n - 1);
    int *eu = cmalloc(mm * sizeof *eu), *ev = cmalloc(mm * sizeof *ev), *ew = cmalloc(mm * sizeof *ew);
    rng_seed(279);
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (i != j) {
                eu[m] = i;
                ev[m] = j;
                ew[m++] = 1 + (int)rng_below(999);
            }
    graph_build(&G, (size_t)n, m, eu, ev, ew, 0);
    cfree(eu);
    cfree(ev);
    cfree(ew);
}

static void row(const char *what, int size) {
    alloc_all(G.n);
    double tf = best_of(REPS, run_floyd, NULL), td = best_of(REPS, run_dijkstra_all, NULL);
    run_floyd(NULL);
    run_dijkstra_all(NULL);
    printf("%-7s %5d %7zu %9zu %11.1f %13.1f %7.2f%s\n", what, size, G.n, G.m, 1e3 * tf, 1e3 * td, td / tf,
           same_distances() ? "" : " DIFFERENT");
    free_all();
    graph_free(&G);
}

static void run_sizes(void) {
    printf("\nFloyd-Warshall against Dijkstra from every vertex; times: median of %d runs;\n"
           "ratio: the time of Dijkstra from every vertex over that of Floyd-Warshall\n", REPS);
    printf("%-7s %5s %7s %9s %11s %13s %7s\n", "graph", "size", "n", "m", "Floyd ms", "Dijkstra ms", "ratio");
    for (int sd = 10; sd <= 40; sd += sd < 20 ? 5 : 10) {
        road_grid(sd);
        row("grid", sd);
    }
    for (int n = 100; n <= 800; n *= 2) {
        dense(n);
        row("dense", n);
    }
    printf("(grid: a side x side road grid, with each road counted both ways in m;\n"
           " dense: n vertices, with an edge each way between every two)\n");
}

int main(void) {
    if (!probe())
        return 1;
    run_town();
    run_sizes();
    return 0;
}
