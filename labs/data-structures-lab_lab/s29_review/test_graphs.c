/* test_graphs.c: tests of graphs.c (Session 29). critical_path is checked against raising every finish time again
 * and again until nothing changes, and widest against a search that keeps only the edges of each capacity or more.
 * The random tests use the same seeds as test_graphs.py, and must print the same totals. */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "graphs.h"

static void test_plan_fixed(void) {
    /* six tasks: 0 and 1 first; 2 after 0 and 1; 3 after 1; 4 after 2 and 3; 5 after 4 */
    int eu[] = {0, 1, 1, 2, 3, 4}, ev[] = {2, 2, 3, 4, 4, 5}, dur[] = {3, 2, 4, 1, 5, 2}, prev[6];
    long long finish[6], want[] = {3, 2, 7, 3, 12, 14};
    int wantp[] = {-1, -1, 0, 1, 2, 4};
    RGraph g;
    rg_build(&g, 6, 6, eu, ev, NULL, 0);
    CHECK_INT(critical_path(&g, dur, finish, prev), 14);
    CHECK(memcmp(finish, want, sizeof want) == 0);
    CHECK(memcmp(prev, wantp, sizeof wantp) == 0);
    rg_free(&g);
    int tu[] = {0, 1}, tv[] = {2, 2}, td[] = {2, 2, 1};         /* two predecessors that end together */
    rg_build(&g, 3, 2, tu, tv, NULL, 0);
    CHECK_INT(critical_path(&g, td, finish, prev), 3);
    CHECK_INT(prev[2], 0);                                      /* the one taken first */
    rg_free(&g);
    int cu[] = {0, 1, 2, 3}, cv[] = {1, 2, 0, 0};               /* a cycle 0 -> 1 -> 2 -> 0, and 3 -> 0 */
    rg_build(&g, 4, 4, cu, cv, NULL, 0);
    CHECK_INT(critical_path(&g, dur, finish, prev), -1);
    rg_free(&g);
    rg_build(&g, 0, 0, cu, cv, NULL, 0);                        /* no tasks */
    CHECK_INT(critical_path(&g, dur, finish, prev), 0);
    rg_free(&g);
}

#define NMAX 20

/* the reference: raise finish[v] to finish[u] + dur[v] for every edge, in rounds, until a round changes nothing;
 * if the n-th round still changes something, there is a cycle (-1) */
static long long by_rounds(size_t n, size_t m, const int *eu, const int *ev, const int *dur, long long *fin) {
    for (size_t v = 0; v < n; v++)
        fin[v] = dur[v];
    for (size_t round = 0; round <= n; round++) {
        int changed = 0;
        for (size_t k = 0; k < m; k++)
            if (fin[eu[k]] + dur[ev[k]] > fin[ev[k]]) {
                fin[ev[k]] = fin[eu[k]] + dur[ev[k]];
                changed = 1;
            }
        if (!changed) {
            long long end = 0;
            for (size_t v = 0; v < n; v++)
                end = fin[v] > end ? fin[v] : end;
            return end;
        }
    }
    return -1;
}

static void test_plan_random(void) {
    int eu[3 * NMAX], ev[3 * NMAX], dur[NMAX], rank[NMAX], prev[NMAX];
    long long finish[NMAX], ref[NMAX], sum = 0;
    int bad = 0, cycles = 0;
    for (int seed = 293; seed <= 294; seed++) {     /* 293: edges from lower to higher rank (no cycle); 294: any */
        rng_seed((uint64_t)seed);
        for (int t = 0; t < 100; t++) {
            size_t n = 1 + rng_below(NMAX), m = rng_below(3 * n + 1);
            for (size_t v = 0; v < n; v++) {
                dur[v] = 1 + (int)rng_below(9);
                rank[v] = (int)v;
            }
            for (size_t i = n - 1; i > 0; i--) {    /* a random order of the tasks, by Fisher-Yates */
                size_t j = rng_below(i + 1);
                int x = rank[i];
                rank[i] = rank[j];
                rank[j] = x;
            }
            size_t mm = 0;
            for (size_t k = 0; k < m; k++) {
                int a = (int)rng_below(n), b = (int)rng_below(n);
                if (seed == 293 && rank[a] > rank[b]) {     /* from the lower rank to the higher */
                    int x = a;
                    a = b;
                    b = x;
                }
                if (seed == 294 || a != b) {        /* with seed 293 a loop is left out; with 294 it is a cycle */
                    eu[mm] = a;
                    ev[mm++] = b;
                }
            }
            RGraph g;
            rg_build(&g, n, mm, eu, ev, NULL, 0);
            long long got = critical_path(&g, dur, finish, prev), want = by_rounds(n, mm, eu, ev, dur, ref);
            bad += got != want;
            if (got == -1)
                cycles++;
            else {
                sum += got;
                bad += memcmp(finish, ref, n * sizeof *ref) != 0;
                for (size_t v = 0; v < n; v++) {    /* prev[v]: a predecessor that ends last, or none */
                    int p = prev[v], has = 0, edge = 0;
                    for (size_t k = 0; k < mm; k++) {
                        has |= ev[k] == (int)v;
                        edge |= p >= 0 && eu[k] == p && ev[k] == (int)v;
                    }
                    bad += p < 0 ? has : !edge || finish[p] + dur[v] != finish[v];
                }
            }
            rg_free(&g);
        }
    }
    CHECK_INT(bad, 0);
    printf("  critical_path: 200 random plans, %d with a cycle; the others end at %lld in all,\n"
           "  as raising the finish times in rounds finds\n", cycles, sum);
}

static void test_widest_fixed(void) {
    int eu[] = {0, 0, 1, 1, 2, 3}, ev[] = {1, 2, 2, 3, 3, 4}, ew[] = {4, 2, 5, 1, 3, 6}, parent[6];
    long long width[6], want[] = {WIDE_INF, 4, 4, 3, 3, 0};
    int wantp[] = {-1, 0, 1, 2, 3, -1};
    RGraph g;
    rg_build(&g, 6, 6, eu, ev, ew, 1);                          /* vertex 5 has no edges */
    CHECK_INT(widest(&g, 0, width, parent), 5);
    CHECK(memcmp(width, want, sizeof want) == 0);
    CHECK(memcmp(parent, wantp, sizeof wantp) == 0);
    CHECK_INT(widest(&g, 5, width, parent), 1);
    CHECK(width[5] == WIDE_INF && width[0] == 0 && parent[0] == -1);
    rg_free(&g);
}

#define WMAX 15

static void test_widest_random(void) {
    int eu[3 * WMAX], ev[3 * WMAX], ew[3 * WMAX], parent[WMAX], seen[WMAX], stack[WMAX];
    long long width[WMAX], ref[WMAX], sum = 0;
    int bad = 0;
    rng_seed(297);
    for (int t = 0; t < 100; t++) {
        size_t n = 1 + rng_below(WMAX), m = rng_below(3 * n + 1);
        for (size_t k = 0; k < m; k++) {
            eu[k] = (int)rng_below(n);
            ev[k] = (int)rng_below(n);
            ew[k] = 1 + (int)rng_below(9);
        }
        int s = (int)rng_below(n);
        RGraph g;
        rg_build(&g, n, m, eu, ev, ew, 1);
        long got = widest(&g, s, width, parent);
        for (size_t v = 0; v < n; v++)
            ref[v] = 0;
        for (int c = 9; c >= 1; c--) {              /* the reference: a search on the edges of capacity >= c */
            int top = 0;
            for (size_t v = 0; v < n; v++)
                seen[v] = 0;
            seen[s] = 1;
            stack[top++] = s;
            while (top > 0) {
                int u = stack[--top];
                if (ref[u] == 0)
                    ref[u] = c;                     /* the largest c that reaches u */
                for (size_t k = 0; k < m; k++)
                    if (ew[k] >= c && (eu[k] == u || ev[k] == u)) {
                        int x = eu[k] == u ? ev[k] : eu[k];
                        if (!seen[x]) {
                            seen[x] = 1;
                            stack[top++] = x;
                        }
                    }
            }
        }
        ref[s] = WIDE_INF;
        long reached = 0;
        for (size_t v = 0; v < n; v++) {
            reached += ref[v] > 0;
            bad += width[v] != ref[v];
            int p = parent[v], ok = (int)v == s || ref[v] == 0 ? p == -1 : 0;
            for (size_t k = 0; !ok && k < m; k++)   /* an edge p - v of capacity >= width[v], with p as wide */
                ok = p >= 0 && ((eu[k] == p && ev[k] == (int)v) || (ev[k] == p && eu[k] == (int)v)) &&
                     ew[k] >= width[v] && width[p] >= width[v];
            bad += !ok;
            if ((int)v != s)
                sum += width[v];
        }
        bad += got != reached;
        rg_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  widest: 100 random graphs, widths %lld in all (the source left out), as a search\n"
           "  on the edges of each capacity or more finds\n", sum);
}

int main(void) {
    test_plan_fixed();
    test_plan_random();
    test_widest_fixed();
    test_widest_random();
    CHECK_INT(heap_now, 0);                 /* everything allocated was freed */
    return report("test_graphs");
}
