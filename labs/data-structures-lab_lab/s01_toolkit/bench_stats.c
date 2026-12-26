/* bench_stats.c: how long does the C sum take for ten million ints? (Session 1) */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "stats.h"

#define N 10000000

static int *data;
static volatile long long sink;           /* stops the compiler from removing the work */

static void run_sum(void *arg) {
    (void)arg;
    sink = sum(data, N);
}

int main(void) {
    data = malloc(N * sizeof *data);
    if (data == NULL)
        return 1;
    for (int i = 0; i < N; i++)
        data[i] = i % 1000;
    /* TODO 1.7: Time sum with best_of and print the time per element */
    (void)run_sum;
    free(data);
    return 0;
}
