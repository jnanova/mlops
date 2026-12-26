/* bench_graph.c: graphs used and measured (Session 25): the shortest way through the maze of data/maze.txt by
 * breadth-first search, and the way that depth-first search finds; both searches on large random grids, with their
 * times and the memory of the compressed arrays; and an order of evaluation of the computational graph of
 * data/compgraph.txt by Kahn's algorithm, then the cycle found when one wrong edge is added. */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "graph.h"

/* a step not written yet stops the benchmark: 0 -> 1 -> 0 is searched, ordered and its cycle found */
static int probe(void) {
    int eu[] = {0, 1}, ev[] = {1, 0}, d[2], p[2], o[2], c[2];
    unsigned char done[2] = {0, 0};
    Graph g, gt = {0, 0, NULL, NULL, NULL};
    const char *step = NULL;
    if (graph_build(&g, 2, 2, eu, ev, NULL, 0) != 0 || g.off[2] != 2 || g.adj[0] != 1)
        step = "graph_build (step 25.1)";
    else if (bfs(&g, 0, d, p) != 2 || d[1] != 1)
        step = "bfs (step 25.2)";
    else if (dfs(&g, 0, o, p) != 2 || o[1] != 1)
        step = "dfs (step 25.3)";
    else if (topo_kahn(&g, o) != 0)
        step = "topo_kahn (step 25.4)";
    else if (graph_transpose(&g, &gt) != 0 || find_cycle(&gt, done, c) != 2)
        step = "find_cycle (step 25.5)";
    graph_free(&g);
    graph_free(&gt);
    if (step != NULL)
        printf("bench_graph: %s is not written yet\n", step);
    return step == NULL;
}

/* ---- the maze ---- */
#define MAXH 40
#define MAXW 80
static char maze[MAXH][MAXW + 2];
static int H, W;

static int maze_graph(Graph *g, int *s, int *t) {   /* a vertex for each cell, an edge for each passage */
    static int eu[2 * MAXH * MAXW], ev[2 * MAXH * MAXW];
    size_t m = 0;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            int u = y * W + x;
            if (maze[y][x] == '#')
                continue;
            if (maze[y][x] == 'S')
                *s = u;
            if (maze[y][x] == 'E')
                *t = u;
            if (x + 1 < W && maze[y][x + 1] != '#') {
                eu[m] = u;
                ev[m++] = u + 1;
            }
            if (y + 1 < H && maze[y + 1][x] != '#') {
                eu[m] = u;
                ev[m++] = u + W;
            }
        }
    return graph_build(g, (size_t)(H * W), m, eu, ev, NULL, 1);
}

static void run_maze(void) {
    FILE *f = fopen("../data/maze.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/maze.txt\n");
        return;
    }
    for (H = 0; H < MAXH && fgets(maze[H], sizeof maze[H], f) != NULL; H++)
        maze[H][strcspn(maze[H], "\n")] = '\0';
    fclose(f);
    W = (int)strlen(maze[0]);
    int open = 0, s = -1, t = -1;
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++)
            open += maze[y][x] != '#';
    Graph g;
    maze_graph(&g, &s, &t);
    static int dist[MAXH * MAXW], parent[MAXH * MAXW], order[MAXH * MAXW], path[MAXH * MAXW];
    long reached = bfs(&g, s, dist, parent);
    size_t k = path_to(parent, s, t, path);
    printf("../data/maze.txt: %d rows of %d characters; %d open cells, %zu passages\n", H, W, open,
           g.m / 2);
    printf("breadth-first search from S reached %ld cells; E is %zu steps away (the dots):\n", reached,
           k - 1);
    for (size_t i = 1; i + 1 < k; i++)
        maze[path[i] / W][path[i] % W] = '.';
    for (int y = 0; y < H; y++)
        printf("  %s\n", maze[y]);
    dfs(&g, s, order, parent);
    size_t kd = path_to(parent, s, t, path), deepest = 0;
    for (int v = 0; v < H * W; v++)
        if (maze[v / W][v % W] != '#') {
            size_t kv = path_to(parent, s, v, path);
            if (kv > deepest)
                deepest = kv;
        }
    printf("depth-first search from S: the way to E in its tree takes %zu steps, not %zu;\n"
           "its stack was %zu cells deep at the most\n", kd - 1, k - 1, deepest);
    graph_free(&g);
}

/* ---- random grids ---- */
static Graph G;
static size_t N, M;
static int *EU, *EV, *D, *P, *O;

static void run_build(void *a) {
    (void)a;
    graph_free(&G);
    graph_build(&G, N, M, EU, EV, NULL, 1);
}

static void run_bfs(void *a) {
    (void)a;
    bfs(&G, 0, D, P);
}

static void run_dfs(void *a) {
    (void)a;
    dfs(&G, 0, O, P);
}

/* a side x side grid of cells, each open with probability 3/4, except the top row, which is all open (so that the
 * corner is joined to the rest); an edge between each two open cells side by side. The same random numbers, in the
 * same order, as grid_edges in bench_graph.py. */
static void grid_edges(int side) {
    unsigned char *open = cmalloc((size_t)side * (size_t)side);
    N = (size_t)side * (size_t)side;
    rng_seed(256);
    for (size_t u = 0; u < N; u++)
        open[u] = rng_below(4) != 0;
    memset(open, 1, (size_t)side);
    M = 0;
    for (int y = 0; y < side; y++)
        for (int x = 0; x < side; x++) {
            int u = y * side + x;
            if (!open[u])
                continue;
            if (x + 1 < side && open[u + 1]) {
                EU[M] = u;
                EV[M++] = u + 1;
            }
            if (y + 1 < side && open[u + side]) {
                EU[M] = u;
                EV[M++] = u + side;
            }
        }
    cfree(open);
}

static void run_grids(void) {
    enum { MAXSIDE = 2000 };
    size_t cells = (size_t)MAXSIDE * MAXSIDE;
    EU = cmalloc(2 * cells * sizeof *EU);
    EV = cmalloc(2 * cells * sizeof *EV);
    D = cmalloc(cells * sizeof *D);
    P = cmalloc(cells * sizeof *P);
    O = cmalloc(cells * sizeof *O);
    printf("\nside x side grids: each cell open with probability 3/4, the top row all open;\n"
           "both searches from the corner; times: median of 3 runs; MB: the arrays off and adj\n");
    printf("%6s %9s %9s %9s %8s %8s %7s %9s %9s\n", "side", "cells", "edges", "build ms", "BFS ms", "DFS ms",
           "MB", "reached", "farthest");
    for (int side = 250; side <= MAXSIDE; side *= 2) {
        grid_edges(side);
        size_t before = heap_now;
        double tb = best_of(3, run_build, NULL);
        size_t bytes = heap_now - before;
        double tq = best_of(3, run_bfs, NULL), td = best_of(3, run_dfs, NULL);
        long reached = bfs(&G, 0, D, P);
        int far = 0;
        for (size_t v = 0; v < N; v++)
            if (D[v] > far)
                far = D[v];
        printf("%6d %9zu %9zu %9.1f %8.1f %8.1f %7.1f %9ld %9d\n", side, N, M, 1e3 * tb, 1e3 * tq, 1e3 * td,
               (double)bytes / 1e6, reached, far);
        graph_free(&G);
    }
    cfree(EU);
    cfree(EV);
    cfree(D);
    cfree(P);
    cfree(O);
}

/* ---- the computational graph ---- */
#define MAXV 32
static char names[MAXV][16];
static int nv;

static int vertex(const char *name) {           /* the number of a name, in the order of first appearance */
    for (int i = 0; i < nv; i++)
        if (strcmp(names[i], name) == 0)
            return i;
    snprintf(names[nv], sizeof names[nv], "%s", name);
    return nv++;
}

static void print_names(const int *a, long k, const char *sep) {
    for (long i = 0; i < k; i++)
        printf("%s%s", i ? sep : "", names[a[i]]);
}

static void run_compgraph(void) {
    FILE *f = fopen("../data/compgraph.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/compgraph.txt\n");
        return;
    }
    int eu[2 * MAXV], ev[2 * MAXV], m = 0;
    char line[128];
    while (fgets(line, sizeof line, f) != NULL && m < 2 * MAXV - 1) {
        char *node = strtok(line, " \n"), *op = strtok(NULL, " \n"), *in;
        if (node == NULL || op == NULL)
            continue;
        int v = vertex(node);
        while ((in = strtok(NULL, " \n")) != NULL && m < 2 * MAXV - 1) {    /* each input -> node */
            eu[m] = vertex(in);
            ev[m++] = v;
        }
    }
    fclose(f);
    int order[MAXV], cyc[MAXV];
    unsigned char done[MAXV];
    for (int wrong = 0; wrong <= 1; wrong++) {
        if (wrong) {                            /* by a slip, h also takes loss as an input */
            eu[m] = vertex("loss");
            ev[m++] = vertex("h");
        }
        Graph g, gt;
        graph_build(&g, (size_t)nv, (size_t)m, eu, ev, NULL, 0);
        long len = topo_kahn(&g, order);
        if (!wrong) {
            printf("\n../data/compgraph.txt: %d nodes and %d edges (input -> node); an order of evaluation\n"
                   "by Kahn's algorithm:\n  ", nv, m);
            print_names(order, len, " ");
            printf("\n");
        } else {
            memset(done, 0, sizeof done);
            for (long i = 0; i < len; i++)
                done[order[i]] = 1;
            graph_transpose(&g, &gt);
            long k = find_cycle(&gt, done, cyc);
            printf("with one wrong edge, loss -> h, Kahn's algorithm orders only %ld of the %d nodes;\n"
                   "the cycle found: ", len, nv);
            print_names(cyc, k, " -> ");
            printf(" -> %s\n", names[cyc[0]]);
            graph_free(&gt);
        }
        graph_free(&g);
    }
}

int main(void) {
    if (!probe())
        return 1;
    run_maze();
    run_grids();
    run_compgraph();
    return 0;
}
