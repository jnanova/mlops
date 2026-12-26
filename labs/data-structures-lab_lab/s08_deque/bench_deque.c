/* bench_deque.c: the sliding-window maximum of a million sensor readings, by the deque and directly (Session 8). */
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "deque.h"

typedef struct { const int *a; size_t n, k; int *out; long long ops; } Job;

static void by_deque(void *arg) {
    Job *j = arg;
    j->ops = window_max(j->a, j->n, j->k, j->out);
}

static void direct(void *arg) {
    Job *j = arg;
    window_max_direct(j->a, j->n, j->k, j->out);
}

int main(void) {
    size_t n = 1000000;
    int *a = cmalloc(n * sizeof *a), *out = cmalloc(n * sizeof *out);
    rng_seed(3);
    int x = 0;
    for (size_t i = 0; i < n; i++) {             /* a random walk: each reading is near the one before */
        x += (int)rng_below(21) - 10;
        a[i] = x;
    }
    printf("n = %zu readings\n%7s %12s %12s %10s\n", n, "k", "deque (ms)", "direct (ms)", "ops / n");
    size_t ks[] = {10, 100, 1000, 10000};
    for (int t = 0; t < 4; t++) {
        Job j = {a, n, ks[t], out, 0};
        double td = best_of(3, by_deque, &j);
        double tx = best_of(ks[t] < 10000 ? 3 : 1, direct, &j);     /* one run of 6 seconds is enough */
        printf("%7zu %12.2f %12.2f %10.3f\n", ks[t], 1e3 * td, 1e3 * tx, (double)j.ops / (double)n);
    }
    cfree(a);
    cfree(out);
    return 0;
}
