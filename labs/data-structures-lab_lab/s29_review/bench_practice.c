/* bench_practice.c: the benchmark of the practice tasks (Session 29): merge_k against sorting all the values with
 * qsort, for 2 million values in more and more runs; and two_colour on road grids, which can be coloured like a
 * chessboard, with one diagonal road added near the start of the search or at its far end. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "practice.h"

/* ---- merging ---- */
#define NV (1 << 21)
static long long *VALS, *ALL, *OUT;
static const long long **RUNS;
static size_t *LEN, K;

static int cmp_ll(const void *a, const void *b) {
    long long x = *(const long long *)a, y = *(const long long *)b;
    return (x > y) - (x < y);
}

static void run_merge(void *a) {
    (void)a;
    merge_k(RUNS, LEN, K, OUT);
}

static void run_qsort(void *a) {           /* all the values, as they lie run after run, sorted by qsort */
    (void)a;
    memcpy(ALL, VALS, NV * sizeof *ALL);
    qsort(ALL, NV, sizeof *ALL, cmp_ll);
}

static void bench_merge(void) {
    long long r0[] = {1, 4}, r1[] = {2, 3}, o[4];
    const long long *pr[] = {r0, r1};
    size_t pl[] = {2, 2};
    if (merge_k(pr, pl, 2, o) != 4 || o[1] != 2 || o[3] != 4) {
        printf("merge_k (step 29.1) is not written yet\n");
        return;
    }
    VALS = cmalloc(NV * sizeof *VALS);
    ALL = cmalloc(NV * sizeof *ALL);
    OUT = cmalloc(NV * sizeof *OUT);
    RUNS = cmalloc(8192 * sizeof *RUNS);
    LEN = cmalloc(8192 * sizeof *LEN);
    printf("merge_k: %d values in k sorted runs of equal length, against qsort of all of them;\n"
           "times: median of 5 runs\n", NV);
    printf("%6s %10s %10s %10s %10s\n", "k", "merge ms", "ns/value", "qsort ms", "the same");
    for (K = 2; K <= 8192; K *= 4) {
        rng_seed(298);
        for (size_t i = 0; i < NV; i++)
            VALS[i] = (long long)rng_below(1000000000);
        size_t len = NV / K;
        for (size_t i = 0; i < K; i++) {     /* run i: values i*len .. (i+1)*len - 1, sorted */
            qsort(VALS + i * len, len, sizeof *VALS, cmp_ll);
            RUNS[i] = VALS + i * len;
            LEN[i] = len;
        }
        double tm = best_of(5, run_merge, NULL), tq = best_of(5, run_qsort, NULL);
        printf("%6zu %10.1f %10.1f %10.1f %10s\n", K, 1e3 * tm, 1e9 * tm / NV, 1e3 * tq,
               memcmp(OUT, ALL, NV * sizeof *OUT) == 0 ? "yes" : "NO");
    }
    cfree(VALS);
    cfree(ALL);
    cfree(OUT);
    cfree(RUNS);
    cfree(LEN);
}

/* ---- two colours ---- */
static RGraph G;
static int *COLOUR, RESULT;

static void run_colour(void *a) {
    (void)a;
    RESULT = two_colour(&G, COLOUR);
}

/* a side x side grid of junctions, each joined to the next in its row and in its column; diag 1 adds the road
 * from junction 0 to side + 1 (the start of the search), diag 2 the road from the far corner back to the one
 * diagonally before it */
static void grid(int sd, int diag) {
    size_t n = (size_t)sd * (size_t)sd, m = 0;
    int *eu = cmalloc((2 * n + 1) * sizeof *eu), *ev = cmalloc((2 * n + 1) * sizeof *ev);
    for (int y = 0; y < sd; y++)
        for (int x = 0; x < sd; x++) {
            int u = y * sd + x;
            if (x + 1 < sd) {
                eu[m] = u;
                ev[m++] = u + 1;
            }
            if (y + 1 < sd) {
                eu[m] = u;
                ev[m++] = u + sd;
            }
        }
    if (diag == 1) {
        eu[m] = 0;
        ev[m++] = sd + 1;
    } else if (diag == 2) {
        eu[m] = (int)n - 1;
        ev[m++] = (int)n - 2 - sd;
    }
    rg_build(&G, n, m, eu, ev, NULL, 1);
    cfree(eu);
    cfree(ev);
}

static void bench_colour(void) {
    int pu[] = {0, 1}, pv[] = {1, 2}, c[3];
    RGraph p;
    rg_build(&p, 3, 2, pu, pv, NULL, 1);
    int r = two_colour(&p, c);
    rg_free(&p);
    if (r != 1 || c[1] != 1 || c[2] != 0) {
        printf("two_colour (step 29.2) is not written yet\n");
        return;
    }
    printf("\ntwo_colour on side x side road grids; times: median of 3 runs; the grid alone can be\n"
           "coloured; one diagonal road makes a triangle, near the start or at the far corner\n");
    printf("%6s %10s %10s %10s %12s %12s\n", "side", "junctions", "grid ms", "ns/junction", "near ms", "far ms");
    for (int sd = 250; sd <= 2000; sd *= 2) {
        double t[3];
        int res[3];
        for (int diag = 0; diag < 3; diag++) {
            grid(sd, diag);
            COLOUR = cmalloc(G.n * sizeof *COLOUR);
            t[diag] = best_of(3, run_colour, NULL);
            res[diag] = RESULT;
            cfree(COLOUR);
            rg_free(&G);
        }
        size_t n = (size_t)sd * (size_t)sd;
        printf("%6d %10zu %10.1f %10.1f %12.3f %12.1f%s\n", sd, n, 1e3 * t[0], 1e9 * t[0] / (double)n,
               1e3 * t[1], 1e3 * t[2], res[0] == 1 && res[1] == 0 && res[2] == 0 ? "" : " WRONG");
    }
}

int main(void) {
    bench_merge();
    bench_colour();
    return 0;
}
