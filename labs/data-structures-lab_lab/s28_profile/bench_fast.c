/* bench_fast.c: what the profile bought (Session 28): Kruskal's algorithm with qsort (Session 27) against Kruskal's
 * algorithm with counting sort (step 28.1) on the road grids of bench_mst.c, with Prim's algorithm beside them,
 * since it is the next place where the time goes. Every road weighs 1 to 99 metres, so the counting sort has 100
 * counters. */
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "heap.h"
#include "graph.h"
#include "mst.h"
#include "fast.h"

/* a step not written yet stops the benchmark: the triangle 0 - 1 - 2 with weights 1, 2, 3 */
static int probe(void) {
    int eu[] = {0, 1, 0}, ev[] = {1, 2, 2}, ew[] = {1, 2, 3}, tree[3];
    long long total = 0;
    const char *step = NULL;
    if (kruskal(3, 3, eu, ev, ew, 1, tree, &total) != 2 || total != 3)
        step = "kruskal (step 27.1)";
    else if (kruskal_counting(3, 3, eu, ev, ew, 3, tree, &total) != 2 || total != 3)
        step = "kruskal_counting (step 28.1)";
    if (step != NULL)
        printf("bench_fast: %s is not written yet\n", step);
    return step == NULL;
}

static size_t N, M;
static int *EU, *EV, *EW, *TREE, *PAR, *KEY;
static Graph G;

static void run_kruskal(void *a) {
    long long total;
    (void)a;
    kruskal(N, M, EU, EV, EW, 1, TREE, &total);
}

static void run_counting(void *a) {
    long long total;
    (void)a;
    kruskal_counting(N, M, EU, EV, EW, 99, TREE, &total);
}

static void run_prim(void *a) {
    long long total;
    (void)a;
    prim(&G, 0, PAR, KEY, &total);
}

/* the road grid of bench_mst.c: the same random numbers, in the same order, as road_grid in bench_fast.py */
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

int main(void) {
    if (!probe())
        return 1;
    enum { MAXSIDE = 1000 };
    size_t cells = (size_t)MAXSIDE * MAXSIDE;
    EU = cmalloc(2 * cells * sizeof *EU);
    EV = cmalloc(2 * cells * sizeof *EV);
    EW = cmalloc(2 * cells * sizeof *EW);
    TREE = cmalloc(cells * sizeof *TREE);
    PAR = cmalloc(cells * sizeof *PAR);
    KEY = cmalloc(cells * sizeof *KEY);
    printf("side x side road grids, roads of 1 to 99 metres; times: median of 3 runs;\n"
           "speed-up: the time with qsort over the time with counting sort\n");
    printf("%6s %9s %11s %12s %9s %9s\n", "side", "roads", "qsort ms", "counting ms", "speed-up", "Prim ms");
    for (int sd = 125; sd <= MAXSIDE; sd *= 2) {
        road_grid(sd);
        graph_build(&G, N, M, EU, EV, EW, 1);
        double tq = best_of(3, run_kruskal, NULL), tc = best_of(3, run_counting, NULL),
               tp = best_of(3, run_prim, NULL);
        long long kt, ct, pt;
        long kk = kruskal(N, M, EU, EV, EW, 1, TREE, &kt);
        long long check = 0;                /* the positions of the kept edges, in order, folded together */
        for (long i = 0; i < kk; i++)
            check = check * 31 + TREE[i];
        long kc = kruskal_counting(N, M, EU, EV, EW, 99, TREE, &ct);
        long long check2 = 0;
        for (long i = 0; i < kc; i++)
            check2 = check2 * 31 + TREE[i];
        prim(&G, 0, PAR, KEY, &pt);
        printf("%6d %9zu %11.1f %12.1f %9.1f %9.1f%s\n", sd, M, 1e3 * tq, 1e3 * tc, tq / tc, 1e3 * tp,
               kk == kc && check == check2 && kt == ct && ct == pt ? "" : " DIFFERENT");
        graph_free(&G);
    }
    printf("(each row: the same roads kept, in the same order, by both; the same metres by Prim)\n");
    cfree(EU);
    cfree(EV);
    cfree(EW);
    cfree(TREE);
    cfree(PAR);
    cfree(KEY);
    return 0;
}
