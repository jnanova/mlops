/* test_practice.c: tests of practice.c (Session 29). merge_k is checked against sorting all the values with qsort,
 * and two_colour against trying every colouring of small graphs. The random tests use the same seeds as
 * test_practice.py, and must print the same totals. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "practice.h"

static int cmp_ll(const void *a, const void *b) {
    long long x = *(const long long *)a, y = *(const long long *)b;
    return (x > y) - (x < y);
}

static void test_merge_fixed(void) {
    long long r0[] = {1, 4, 9}, r1[] = {2, 3, 10, 11}, r3[] = {4, 5}, out[16];
    const long long *runs[] = {r0, r1, NULL, r3};
    size_t len[] = {3, 4, 0, 2};
    long long want[] = {1, 2, 3, 4, 4, 5, 9, 10, 11};
    CHECK_INT(merge_k(runs, len, 4, out), 9);
    CHECK(memcmp(out, want, sizeof want) == 0);
    CHECK_INT(merge_k(runs, len, 0, out), 0);           /* no runs */
    CHECK_INT(merge_k(runs + 2, len + 2, 1, out), 0);   /* one empty run */
    CHECK_INT(merge_k(runs + 1, len + 1, 1, out), 4);   /* one run: copied */
    CHECK(out[0] == 2 && out[3] == 11);
}

#define KMAX 12
#define LMAX 20

static void test_merge_random(void) {
    static long long vals[KMAX][LMAX], out[KMAX * LMAX], ref[KMAX * LMAX];
    const long long *runs[KMAX];
    size_t len[KMAX];
    long long h = 0, total = 0;
    int bad = 0;
    rng_seed(291);
    for (int t = 0; t < 100; t++) {
        size_t k = rng_below(KMAX + 1), n = 0;
        for (size_t i = 0; i < k; i++) {
            len[i] = rng_below(LMAX + 1);
            long long v = (long long)rng_below(10);
            for (size_t j = 0; j < len[i]; j++) {
                vals[i][j] = v;             /* a sorted run: each value 0 to 5 above the one before */
                ref[n++] = v;
                v += (long long)rng_below(6);
            }
            runs[i] = vals[i];
        }
        qsort(ref, n, sizeof *ref, cmp_ll);
        long got = merge_k(runs, len, k, out);
        bad += got != (long)n || (n > 0 && memcmp(out, ref, n * sizeof *out) != 0);
        for (size_t i = 0; i < n; i++)
            h = (h * 31 + out[i]) % 1000000007;
        total += (long long)n;
    }
    CHECK_INT(bad, 0);
    printf("  merge_k: 100 random sets of runs, %lld values, the same as sorting them all;\n"
           "  checksum %lld\n", total, h);
}

/* brute force: 1 if some colouring of the n <= 14 vertices with 0 and 1 makes every edge join two colours */
static int colourable(size_t n, size_t m, const int *eu, const int *ev) {
    for (unsigned c = 0; c < (1u << n); c++) {
        size_t k = 0;
        while (k < m && ((c >> eu[k]) & 1) != ((c >> ev[k]) & 1))
            k++;
        if (k == m)
            return 1;
    }
    return 0;
}

static int colours_are(const int *eu, const int *ev, size_t n, size_t m, const int *want) {
    RGraph g;
    int c[16];
    if (rg_build(&g, n, m, eu, ev, NULL, 1) != 0)
        return -1;
    int r = two_colour(&g, c);
    rg_free(&g);
    return r == 1 && memcmp(c, want, n * sizeof *c) == 0;
}

static void test_colour_fixed(void) {
    int pu[] = {0, 1, 2}, pv[] = {1, 2, 3}, path[] = {0, 1, 0, 1};
    CHECK(colours_are(pu, pv, 4, 3, path));                     /* a path */
    int su[] = {0, 1, 2, 3}, sv[] = {1, 2, 3, 0};
    CHECK(colours_are(su, sv, 4, 4, path));                     /* a square */
    int none[] = {0, 0, 0};
    CHECK(colours_are(pu, pv, 3, 0, none));                     /* no edges: every vertex starts a search */
    int tu[] = {0, 2}, tv[] = {1, 3};
    CHECK(colours_are(tu, tv, 4, 2, path));                     /* two pieces */
    RGraph g;
    int c[8];
    int xu[] = {0, 1, 2}, xv[] = {1, 2, 0};                     /* a triangle */
    rg_build(&g, 3, 3, xu, xv, NULL, 1);
    CHECK_INT(two_colour(&g, c), 0);
    rg_free(&g);
    int du[] = {0, 1, 2, 3, 0}, dv[] = {1, 2, 3, 0, 2};         /* a square with a diagonal */
    rg_build(&g, 4, 5, du, dv, NULL, 1);
    CHECK_INT(two_colour(&g, c), 0);
    rg_free(&g);
    int lu[] = {0, 1}, lv[] = {1, 1};                           /* a loop at 1 */
    rg_build(&g, 2, 2, lu, lv, NULL, 1);
    CHECK_INT(two_colour(&g, c), 0);
    rg_free(&g);
}

static void test_colour_random(void) {
    int eu[32], ev[32], c[16], piece[16];
    int bad = 0, yes = 0;
    rng_seed(292);
    for (int t = 0; t < 200; t++) {
        size_t n = 1 + rng_below(12), m = rng_below(2 * n + 1);
        for (size_t k = 0; k < m; k++) {
            eu[k] = (int)rng_below(n);
            ev[k] = (int)rng_below(n);
        }
        RGraph g;
        rg_build(&g, n, m, eu, ev, NULL, 1);
        int got = two_colour(&g, c), want = colourable(n, m, eu, ev);
        bad += got != want;
        if (got == 1) {
            yes++;
            for (size_t k = 0; k < m; k++)
                bad += c[eu[k]] == c[ev[k]];                    /* every edge joins two colours */
            for (size_t v = 0; v < n; v++)
                piece[v] = (int)v;
            for (int changed = 1; changed;) {                   /* piece[v]: the smallest vertex of v's piece */
                changed = 0;
                for (size_t k = 0; k < m; k++) {
                    int a = piece[eu[k]] < piece[ev[k]] ? piece[eu[k]] : piece[ev[k]];
                    if (piece[eu[k]] != a || piece[ev[k]] != a)
                        changed = 1, piece[eu[k]] = piece[ev[k]] = a;
                }
            }
            for (size_t v = 0; v < n; v++)
                bad += piece[v] == (int)v && c[v] != 0;         /* each search starts with colour 0 */
        }
        rg_free(&g);
    }
    CHECK_INT(bad, 0);
    printf("  two_colour: 200 random graphs, %d of them two-colourable, as trying every colouring finds\n", yes);
}

int main(void) {
    test_merge_fixed();
    test_merge_random();
    test_colour_fixed();
    test_colour_random();
    CHECK_INT(heap_now, 0);                 /* everything allocated was freed */
    return report("test_practice");
}
