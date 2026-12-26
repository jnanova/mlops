/* bench_bsearch.c: binary search against a linear scan (Session 3). */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "bsearch.h"

typedef struct { int *a; size_t n; int *q; int nq; int binary; } Job;
static volatile size_t sink;

static void run(void *arg) {
    Job *j = arg;
    size_t s = 0;
    for (int k = 0; k < j->nq; k++)
        s += j->binary ? lower_bound(j->a, j->n, j->q[k]) : linear_lower(j->a, j->n, j->q[k]);
    sink = s;
}

int main(void) {
    printf("%10s %16s %20s %20s\n", "n", "probes/search", "binary ns/search", "linear ns/search");
    for (size_t n = 1000; n <= 16000000; n *= 4) {
        Job j = {malloc(n * sizeof(int)), n, malloc(1000 * sizeof(int)), 1000, 1};
        for (size_t i = 0; i < n; i++)
            j.a[i] = (int)(2 * i);
        rng_seed(5);
        for (int k = 0; k < j.nq; k++)
            j.q[k] = (int)rng_below(2 * n);
        bs_probes = 0;
        run(&j);
        double probes = (double)bs_probes / j.nq;
        double tb = best_of(7, run, &j);
        j.binary = 0;
        if (n <= 1000000) {
            double tl = best_of(3, run, &j);
            printf("%10zu %16.2f %20.1f %20.1f\n", n, probes, 1e9 * tb / j.nq, 1e9 * tl / j.nq);
        } else {
            printf("%10zu %16.2f %20.1f %20s\n", n, probes, 1e9 * tb / j.nq, "(too slow)");
        }
        free(j.a);
        free(j.q);
    }
    return 0;
}
