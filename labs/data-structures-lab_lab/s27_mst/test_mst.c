/* test_mst.c: tests of mst.c (Session 27). The random tests use the same seeds as test_mst.py, and must give the
 * same totals. A spanning forest is checked to be minimum by the cycle property: no edge outside it is lighter than
 * the heaviest edge of the path that the forest has between its ends. */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "mst.h"

#define MAXN 30
#define MAXM (4 * MAXN)
static int EU[MAXM], EV[MAXM], EW[MAXM];

/* a random graph: n in 1 .. 30, m in 0 .. 4n edges u - v with weights lo .. hi, drawn in the same order as rand_edges
 * in test_mst.py */
static size_t rand_edges(size_t *m, int lo, int hi) {
    size_t n = 1 + rng_below(MAXN);
    *m = rng_below(4 * n + 1);
    for (size_t k = 0; k < *m; k++) {
        EU[k] = (int)rng_below(n);
        EV[k] = (int)rng_below(n);
        EW[k] = lo + (int)rng_below((uint64_t)(hi - lo + 1));
    }
    return n;
}

/* the heaviest edge on the path from u to v in the forest of the edges tree[0..t-1]: walks from u by depth-first
 * search; returns 1 and the weight in *heavy if v is reached, else 0 */
static int path_max(size_t n, const int *tree, long t, int u, int v, int *heavy) {
    int stack[MAXN], best[MAXN], seen[MAXN] = {0}, top = 0;
    stack[top++] = u;
    seen[u] = 1;
    best[u] = -1000000;
    while (top > 0) {
        int x = stack[--top];
        if (x == v) {
            *heavy = best[x];
            return 1;
        }
        for (long i = 0; i < t; i++) {
            int k = tree[i], y = EU[k] == x ? EV[k] : EV[k] == x ? EU[k] : -1;
            if (y >= 0 && !seen[y]) {
                seen[y] = 1;
                best[y] = best[x] > EW[k] ? best[x] : EW[k];
                stack[top++] = y;
            }
        }
    }
    (void)n;
    return 0;
}

/* the number of connected pieces of the graph, by a forest of all its edges */
static size_t pieces(size_t n, size_t m) {
    int root[MAXN];
    size_t c = n;
    for (size_t v = 0; v < n; v++)
        root[v] = (int)v;
    for (size_t k = 0; k < m; k++) {
        int a = EU[k], b = EV[k];
        while (root[a] != a)
            a = root[a];
        while (root[b] != b)
            b = root[b];
        if (a != b) {
            root[a] = b;
            c--;
        }
    }
    return c;
}

static void test_fixed(void) {
    /* the graph of Lecture 43: a .. h = 0 .. 7 */
    int eu[] = {0, 0, 1, 1, 2, 2, 3, 4, 5, 6, 5, 3}, ev[] = {1, 4, 2, 5, 3, 6, 7, 5, 6, 7, 2, 6};
    int ew[] = {4, 7, 9, 8, 6, 2, 5, 10, 1, 12, 3, 11};
    int tree[12], want[] = {8, 5, 0, 6, 4, 1, 3};
    long long total;
    CHECK_INT(kruskal(8, 12, eu, ev, ew, 1, tree, &total), 7);
    CHECK_INT(total, 33);
    CHECK(memcmp(tree, want, sizeof want) == 0);
    CHECK_INT(kruskal(8, 12, eu, ev, ew, 3, tree, &total), 5);    /* stop at three trees: {a, b}, {e}, the rest */
    CHECK_INT(total, 18);
    Graph g;
    graph_build(&g, 8, 12, eu, ev, ew, 1);
    int parent[8], key[8];
    int wpar[] = {-1, 0, 6, 2, 0, 1, 5, 3}, wkey[] = {0, 4, 2, 6, 7, 8, 1, 5};
    CHECK_INT(prim(&g, 0, parent, key, &total), 8);
    CHECK_INT(total, 33);
    CHECK(memcmp(parent, wpar, sizeof wpar) == 0 && memcmp(key, wkey, sizeof wkey) == 0);
    graph_free(&g);
    /* two pieces, {0, 1, 2} and {3, 4}, and a loop; a negative weight is allowed */
    int pu[] = {0, 1, 2, 3, 2}, pv[] = {1, 2, 0, 4, 2}, pw[] = {5, -2, 3, 7, 1};
    CHECK_INT(kruskal(5, 5, pu, pv, pw, 1, tree, &total), 3);     /* a forest of two trees */
    CHECK_INT(total, 8);
    graph_build(&g, 5, 5, pu, pv, pw, 1);
    CHECK_INT(prim(&g, 1, parent, key, &total), 3);
    CHECK(total == 1 && parent[3] == -1 && parent[4] == -1 && key[3] == 0);
    CHECK_INT(prim(&g, 4, parent, key, &total), 2);
    CHECK(total == 7 && parent[3] == 4 && parent[0] == -1);
    graph_free(&g);
}

static void test_random(void) {
    int tree[MAXM], parent[MAXN], key[MAXN];
    long long total, ptotal, sum = 0, psum = 0, h = 0;
    long kept_all = 0;
    int bad = 0;
    Graph g;
    rng_seed(271);                          /* weights -5 .. 20: Kruskal against the cycle property and Prim */
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m, -5, 20);
        long kept = kruskal(n, m, EU, EV, EW, 1, tree, &total);
        bad += kept != (long)(n - pieces(n, m));
        unsigned char in[MAXM] = {0};
        for (long i = 0; i < kept; i++) {
            in[tree[i]] = 1;
            h += (i + 1) * (tree[i] + 1);
        }
        for (size_t k = 0; k < m; k++) {    /* the cycle property, for every edge left out */
            int heavy;
            if (!in[k])
                bad += !path_max(n, tree, kept, EU[k], EV[k], &heavy) || heavy > EW[k];
        }
        graph_build(&g, n, m, EU, EV, EW, 1);
        ptotal = 0;
        long joined = 0;
        unsigned char done[MAXN] = {0};
        for (size_t s = 0; s < n; s++)      /* Prim from each piece: a minimum spanning forest */
            if (!done[s]) {
                long long part;
                joined += prim(&g, (int)s, parent, key, &part);
                ptotal += part;
                for (size_t v = 0; v < n; v++)
                    done[v] |= v == s || parent[v] >= 0;
            }
        bad += joined != (long)n || ptotal != total;
        graph_free(&g);
        kept_all += kept;
        sum += total;
        psum += ptotal;
    }
    CHECK_INT(bad, 0);
    printf("  kruskal, prim: 100 random graphs, %ld edges kept, total weight %lld (Prim %lld),\n"
           "  checksum %lld\n", kept_all, sum, psum, h);

    rng_seed(272);                          /* stopping at k trees: a prefix of the full run */
    long kept_k = 0;
    sum = 0;
    for (int t = 0; t < 100; t++) {
        size_t m, n = rand_edges(&m, 1, 20);
        size_t k = 1 + rng_below(n);
        int full[MAXM];
        long long ftotal, part = 0;
        long kf = kruskal(n, m, EU, EV, EW, 1, full, &ftotal);
        long kk = kruskal(n, m, EU, EV, EW, k, tree, &total);
        size_t c = pieces(n, m), want = n - (k > c ? k : c);
        bad += kk != (long)want || memcmp(tree, full, (size_t)kk * sizeof *tree) != 0 || kk > kf;
        for (long i = 0; i < kk; i++)
            part += EW[full[i]];
        bad += part != total;
        kept_k += kk;
        sum += total;
    }
    CHECK_INT(bad, 0);
    printf("  kruskal down to k trees: 100 random graphs, %ld edges kept, total weight %lld\n", kept_k, sum);
}

int main(void) {
    test_fixed();
    test_random();
    CHECK_INT(heap_now, 0);                 /* everything allocated was freed */
    return report("test_mst");
}
