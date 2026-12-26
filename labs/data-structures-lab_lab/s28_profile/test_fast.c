/* test_fast.c: tests of fast.c (Session 28). kruskal_counting must keep exactly the edges that kruskal of Session 27
 * keeps, in the same order. The random tests use the same seeds as test_fast.py, and must give the same totals. */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "mst.h"
#include "fast.h"

#define MAXN 30
#define MAXM (4 * MAXN)
static int EU[MAXM], EV[MAXM], EW[MAXM];

/* a random graph: n in 1 .. 30, m in 0 .. 4n edges u - v with weights 0 .. maxw, drawn in the same order as
 * rand_edges in test_fast.py */
static size_t rand_edges(size_t *m, int maxw) {
    size_t n = 1 + rng_below(MAXN);
    *m = rng_below(4 * n + 1);
    for (size_t k = 0; k < *m; k++) {
        EU[k] = (int)rng_below(n);
        EV[k] = (int)rng_below(n);
        EW[k] = (int)rng_below((uint64_t)maxw + 1);
    }
    return n;
}

static void test_fixed(void) {
    /* the graph of Lecture 43: a .. h = 0 .. 7 */
    int eu[] = {0, 0, 1, 1, 2, 2, 3, 4, 5, 6, 5, 3}, ev[] = {1, 4, 2, 5, 3, 6, 7, 5, 6, 7, 2, 6};
    int ew[] = {4, 7, 9, 8, 6, 2, 5, 10, 1, 12, 3, 11}, want[] = {8, 5, 0, 6, 4, 1, 3}, tree[12];
    long long total = -1;
    CHECK_INT(kruskal_counting(8, 12, eu, ev, ew, 12, tree, &total), 7);
    CHECK_INT(total, 33);
    CHECK(memcmp(tree, want, sizeof want) == 0);
    CHECK_INT(kruskal_counting(8, 12, eu, ev, ew, 11, tree, &total), -1);    /* 12 is outside 0 .. 11 */
    CHECK_INT(kruskal_counting(3, 0, eu, ev, ew, 5, tree, &total), 0);       /* no edges: nothing kept */
    CHECK_INT(total, 0);
    int tu[] = {0, 1, 0}, tv[] = {1, 2, 2}, tw[] = {1, 1, 1};               /* a triangle of equal weights */
    CHECK_INT(kruskal_counting(3, 3, tu, tv, tw, 1, tree, &total), 2);
    CHECK(tree[0] == 0 && tree[1] == 1 && total == 2);                      /* the first two, as kruskal */
}

static void test_random(void) {
    int tree[MAXM], ref[MAXM];
    long long total, rtotal, sum = 0, h = 0;
    long kept_all = 0;
    int bad = 0;
    for (int seed = 281; seed <= 282; seed++) {
        rng_seed((uint64_t)seed);           /* 281: weights 0 .. 20; 282: 0 .. 2, many equal weights */
        int maxw = seed == 281 ? 20 : 2;
        for (int t = 0; t < 100; t++) {
            size_t m, n = rand_edges(&m, maxw);
            long kept = kruskal_counting(n, m, EU, EV, EW, maxw, tree, &total);
            long rk = kruskal(n, m, EU, EV, EW, 1, ref, &rtotal);
            bad += kept != rk || total != rtotal || memcmp(tree, ref, (size_t)(kept > 0 ? kept : 0) * sizeof *tree);
            for (long i = 0; i < kept; i++)
                h += (i + 1) * (tree[i] + 1);
            kept_all += kept;
            sum += total;
        }
    }
    CHECK_INT(bad, 0);
    printf("  kruskal_counting: 200 random graphs, %ld edges kept, total weight %lld,\n"
           "  checksum %lld (the same edges as kruskal)\n", kept_all, sum, h);
}

int main(void) {
    test_fixed();
    test_random();
    CHECK_INT(heap_now, 0);                 /* everything allocated was freed */
    return report("test_fast");
}
