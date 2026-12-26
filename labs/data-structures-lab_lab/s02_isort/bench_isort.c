/* bench_isort.c: the doubling experiment for insertion sort (Session 2). */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "isort.h"

typedef struct { int *a, *work; size_t n; } Job;

static void run(void *arg) {               /* sort a fresh copy of the same input each time */
    Job *j = arg;
    for (size_t i = 0; i < j->n; i++)
        j->work[i] = j->a[i];
    isort(j->work, j->n, NULL);
}

int main(void) {
    printf("%8s %14s %12s %8s\n", "n", "comparisons", "time (s)", "ratio");
    double prev = 0;
    /* TODO 2.3: For n = 1000, 2000, ..., 64000: count once, time with best_of, print the ratio of times */
    (void)prev; (void)run;
    return 0;
}
