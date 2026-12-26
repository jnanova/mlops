/* bench_msort.c: merge sort against the C library's qsort (Session 4). */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "msort.h"

typedef struct { int *a, *work; size_t n; int use_qsort; } Job;
static int cmp(const void *x, const void *y) { int a = *(const int *)x, b = *(const int *)y; return (a > b) - (a < b); }

static void run(void *arg) {
    Job *j = arg;
    for (size_t i = 0; i < j->n; i++)
        j->work[i] = j->a[i];
    if (j->use_qsort)
        qsort(j->work, j->n, sizeof(int), cmp);
    else
        msort(j->work, j->n, NULL);
}

int main(void) {
    printf("%9s %13s %8s %6s %11s %11s %10s\n", "n", "comparisons", "/n lg n", "depth", "peak bytes",
           "msort (s)", "qsort (s)");
    for (size_t n = 125000; n <= 8000000; n *= 4) {
        Job j = {malloc(n * sizeof(int)), malloc(n * sizeof(int)), n, 0};
        rng_seed(1);
        for (size_t i = 0; i < n; i++)
            j.a[i] = (int)rng_below(1000000000);
        MsortStats st = {0, 0};
        for (size_t i = 0; i < n; i++)
            j.work[i] = j.a[i];
        heap_reset();
        msort(j.work, n, &st);
        double tm = best_of(5, run, &j);
        j.use_qsort = 1;
        double tq = best_of(5, run, &j);
        printf("%9zu %13lld %8.3f %6d %11zu %11.4f %10.4f\n", n, st.comparisons,
               st.comparisons / (n * log2((double)n)), st.max_depth, heap_peak, tm, tq);
        free(j.a);
        free(j.work);
    }
    return 0;
}
