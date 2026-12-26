/* bench_bst.c: the shape of a binary search tree measured (Session 13): random and increasing insertion orders, and
 * the nodes a range query visits. */
#include <math.h>
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "bst.h"

static long long *K;
static size_t N;
static Bst T;

static void shuffled(size_t n) {               /* K = 0 .. n-1 in a random order (Fisher-Yates, as Rng.shuffle) */
    for (size_t i = 0; i < n; i++)
        K[i] = (long long)i;
    for (size_t i = n - 1; i > 0; i--) {
        size_t j = rng_below(i + 1);
        long long x = K[i];
        K[i] = K[j];
        K[j] = x;
    }
}

static void build(void *arg) {
    (void)arg;
    bst_free(&T);
    for (size_t i = 0; i < N; i++)
        bst_insert(&T, K[i]);
}

static void search_all(void *arg) {
    (void)arg;
    for (size_t i = 0; i < N; i++)
        bst_contains(&T, K[i]);
}

int main(void) {
    printf("random insertion orders (keys 0 .. n-1 shuffled): the height and the comparisons of a successful search\n");
    printf("averaged over 1000000/n trees; the times are the median of 3 runs on the last tree\n");
    printf("%9s %6s %8s %8s %12s %14s %11s %11s\n", "n", "trees", "height", "log2 n", "compares a", "2(1+1/n)H_n-3",
           "insert ns", "search ns");
    printf("%9s %6s %8s %8s %12s %14s %11s %11s\n", "", "", "", "", "search", "", "a key", "a key");
    for (N = 1000; N <= 1000000; N *= 10) {
        K = cmalloc(N * sizeof *K);
        rng_seed(22);
        int trees = (int)(1000000 / N);
        double hsum = 0, csum = 0;
        for (int r = 0; r < trees; r++) {
            shuffled(N);
            build(NULL);
            T.compares = 0;
            search_all(NULL);
            hsum += bst_height(&T);
            csum += (double)T.compares / (double)N;
        }
        double tb = best_of(3, build, NULL), ts = best_of(3, search_all, NULL);
        double H = 0;
        for (size_t i = 1; i <= N; i++)
            H += 1.0 / (double)i;
        printf("%9zu %6d %8.1f %8.1f %12.2f %14.2f %11.1f %11.1f\n", N, trees, hsum / trees, log2((double)N),
               csum / trees, 2 * (1 + 1.0 / (double)N) * H - 3, 1e9 * tb / (double)N, 1e9 * ts / (double)N);
        cfree(K);
    }

    printf("\nincreasing insertion order (0, 1, 2, ...)\n");
    printf("%9s %7s %16s %10s %7s\n", "n", "height", "compares/insert", "ms", "ratio");
    double prev = 0;
    for (N = 1000; N <= 16000; N *= 2) {
        K = cmalloc(N * sizeof *K);
        for (size_t i = 0; i < N; i++)
            K[i] = (long long)i;
        T.compares = 0;
        double tb = best_of(3, build, NULL);
        char ratio[16] = "";
        if (prev > 0)
            snprintf(ratio, sizeof ratio, "%.2f", tb / prev);
        printf("%9zu %7d %16.1f %10.1f %7s\n", N, bst_height(&T), (double)T.compares / (double)N, 1e3 * tb, ratio);
        prev = tb;
        cfree(K);
    }
    bst_free(&T);

    printf("\nrange queries on a random tree of 100000 keys (0 .. 99999), 100 queries of each width\n");
    printf("%9s %12s %14s\n", "width", "keys found", "nodes visited");
    N = 100000;
    K = cmalloc(N * sizeof *K);
    rng_seed(23);
    shuffled(N);
    build(NULL);
    long long *out = cmalloc(N * sizeof *out);
    for (long long w = 10; w <= 10000; w *= 10) {
        long long found = 0;
        T.visits = 0;
        for (int q = 0; q < 100; q++) {
            long long lo = (long long)rng_below(N - (size_t)w + 1);
            found += (long long)bst_range(&T, lo, lo + w - 1, out);
        }
        printf("%9lld %12.1f %14.1f\n", w, found / 100.0, T.visits / 100.0);
    }
    printf("(the tree has height %d)\n", bst_height(&T));
    cfree(out);
    cfree(K);
    bst_free(&T);
    return 0;
}
