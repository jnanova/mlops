/* bench_probe.c: probes per search against the load factor, tombstones that pile up, and the time per operation
 * (Session 10). bench_probe.py makes the same tables and prints the same probe counts. */
#include <math.h>
#include <stdio.h>
#include "bench.h"
#include "probe.h"

#define M 65536

/* average probes of a successful search (each of the n keys key0 .. once) and of an unsuccessful one (20000 keys
 * miss0 .. that are not in the table) */
static void search_costs(ProbeTab *t, size_t n, double *succ, double *fail) {
    char key[24];
    t->probes = 0;
    for (size_t i = 0; i < n; i++) {
        sprintf(key, "key%zu", i);
        pt_find(t, key);
    }
    *succ = (double)t->probes / (double)n;
    t->probes = 0;
    for (size_t i = 0; i < 20000; i++) {
        sprintf(key, "miss%zu", i);
        pt_find(t, key);
    }
    *fail = (double)t->probes / 20000.0;
}

/* Probes of an unsuccessful search at load a when the home slot is the low bits of h alone (fold = 0) or home_slot
 * (fold = 1): linear probing simulated on an array of flags, with the same keys as the table. */
static double fail_cost(double a, int fold) {
    unsigned char *full = ccalloc(M, 1);
    char key[24];
    long long probes = 0;
    for (size_t i = 0; i < (size_t)(a * M); i++) {
        sprintf(key, "key%zu", i);
        uint64_t h = fnv1a(key);
        size_t j = fold ? home_slot(h, M) : (size_t)(h & (M - 1));
        while (full[j])
            j = (j + 1) & (M - 1);
        full[j] = 1;
    }
    for (size_t i = 0; i < 20000; i++) {
        sprintf(key, "miss%zu", i);
        uint64_t h = fnv1a(key);
        size_t j = fold ? home_slot(h, M) : (size_t)(h & (M - 1));
        for (probes++; full[j]; probes++)
            j = (j + 1) & (M - 1);
    }
    cfree(full);
    return (double)probes / 20000.0;
}

int main(void) {
    ProbeTab t;
    char key[24];
    pt_init(&t, M, 0);                                  /* never resized: the load factor is ours to set */
    printf("probes per search in a table of %d slots, measured and predicted\n", M);
    printf("%5s %7s %15s %10s %18s %16s\n", "load", "found", "1/2(1+1/(1-a))", "not found", "1/2(1+1/(1-a)^2)",
           "uniform 1/(1-a)");
    double loads[] = {0.1, 0.25, 0.5, 0.75, 0.9, 0.95};
    size_t n = 0;
    for (int k = 0; k < 6; k++) {
        double a = loads[k], succ, fail;
        /* TODO 10.9: Add keys key<n> until n reaches a * M; measure both searches; print them beside the formulas */
        (void)a; (void)succ; (void)fail; (void)search_costs;
    }
    pt_free(&t);

    printf("\nprobes of a search that fails, with the home slot from the low bits of h, and folded\n");
    printf("%6s %10s %10s %12s\n", "load", "low bits", "folded", "predicted");
    for (int k = 1; k <= 3; k++) {
        double a = 0.25 * k;
        printf("%6.2f %10.2f %10.2f %12.2f\n", a, fail_cost(a, 0), fail_cost(a, 1), 0.5 * (1 + 1 / ((1 - a) * (1 - a))));
    }

    printf("\ntombstones: a table of %d slots holding %d keys; each step deletes one key and adds a new one\n", M, M / 2);
    printf("%8s %8s %10s %10s\n", "steps", "used/m", "found", "not found");
    pt_init(&t, M, 0);
    for (n = 0; n < M / 2; n++) {
        sprintf(key, "key%zu", n);
        pt_add(&t, key, 1);
    }
    size_t lo = 0;                                      /* the live keys are key<lo> .. key<n-1> */
    for (int step = 0; step <= 40000; step++) {
        if (step % 10000 == 0) {
            double succ, fail;
            t.probes = 0;
            for (size_t i = lo; i < n; i++) {
                sprintf(key, "key%zu", i);
                pt_find(&t, key);
            }
            succ = (double)t.probes / (double)(n - lo);
            search_costs(&t, 0, &fail, &fail);
            printf("%8d %8.2f %10.2f %10.2f\n", step, (double)t.used / M, succ, fail);
        }
        sprintf(key, "key%zu", lo++);                   /* delete the oldest key, add a new one */
        pt_delete(&t, key);
        sprintf(key, "key%zu", n++);
        pt_add(&t, key, 1);
    }
    pt_rehash(&t);
    double succ, fail;
    search_costs(&t, 0, &fail, &fail);
    printf("after pt_rehash: used/m %.2f, not found %.2f probes\n", (double)t.used / M, fail);
    pt_free(&t);

    printf("\n%9s %10s %10s\n", "keys", "add ns", "find ns");
    size_t sizes[] = {10000, 100000, 1000000};
    for (int s = 0; s < 3; s++) {
        size_t N = sizes[s];
        pt_init(&t, 8, 0.5);
        double t0 = now();
        for (size_t i = 0; i < N; i++) {
            sprintf(key, "key%zu", i);
            pt_add(&t, key, 1);
        }
        double ta = now() - t0;
        t0 = now();
        for (size_t i = 0; i < N; i++) {
            sprintf(key, "key%zu", i);
            pt_find(&t, key);
        }
        double tf = now() - t0;
        printf("%9zu %10.1f %10.1f\n", N, 1e9 * ta / N, 1e9 * tf / N);
        pt_free(&t);
    }
    (void)succ;
    return 0;
}
