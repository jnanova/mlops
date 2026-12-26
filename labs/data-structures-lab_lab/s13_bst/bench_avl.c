/* bench_avl.c: AVL trees measured (Session 13, extension): their height for increasing and random insertion orders,
 * against the bound 1.44 log2(n + 2), and the rotations they cost. */
#include <math.h>
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "avl.h"

static long long *K;
static size_t N;
static Avl T;

static void build(void *arg) {
    (void)arg;
    avl_free(&T);
    for (size_t i = 0; i < N; i++)
        avl_insert(&T, K[i]);
}

int main(void) {
    N = 1000;                                   /* first make sure that the tree balances: without rebalance (step
                                                   13.13) increasing keys would make a path, and the runs below
                                                   would take hours */
    K = cmalloc(N * sizeof *K);
    for (size_t i = 0; i < N; i++)
        K[i] = (long long)i;
    build(NULL);
    cfree(K);
    if (!avl_check(&T) || avl_height(&T) > 20) {
        printf("the AVL tree is not balanced: write steps 13.11 to 13.13 first\n");
        avl_free(&T);
        return 0;
    }
    printf("AVL trees: height against the bound 1.44 log2(n + 2) - 0.33, median of 3 builds\n");
    printf("%-11s %9s %7s %8s %7s %15s %11s\n", "order", "n", "height", "log2 n", "bound", "rotations a key",
           "insert ns");
    for (int order = 0; order < 2; order++)
        for (N = 1000; N <= 1000000; N *= 10) {
            K = cmalloc(N * sizeof *K);
            for (size_t i = 0; i < N; i++)
                K[i] = (long long)i;
            if (order == 1) {
                rng_seed(22);                       /* the first random order of bench_bst */
                for (size_t i = N - 1; i > 0; i--) {
                    size_t j = rng_below(i + 1);
                    long long x = K[i];
                    K[i] = K[j];
                    K[j] = x;
                }
            }
            double t = best_of(3, build, NULL);
            printf("%-11s %9zu %7d %8.1f %7.1f %15.3f %11.1f\n", order ? "random" : "increasing", N, avl_height(&T),
                   log2((double)N), 1.4405 * log2((double)N + 2) - 0.3277, (double)T.rotations / (double)N,
                   1e9 * t / (double)N);
            cfree(K);
        }
    avl_free(&T);
    return 0;
}
