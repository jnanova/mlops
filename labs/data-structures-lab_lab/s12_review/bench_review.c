/* bench_review.c: two of the practice tasks measured (Session 12): two numbers with a given sum by a map and by
 * trying every pair, and the moves of a queue made of two stacks for three orders of joins and leaves. */
#include <stdio.h>
#include "bench.h"
#include "rng.h"
#include "review.h"

static long long *A;
static size_t N;
static volatile int sink;

static void by_map(void *arg) {
    (void)arg;
    size_t i, j;
    sink = two_sum(A, N, 1, &i, &j);            /* the values are even and the target odd: there is no pair */
}

static void every_pair(void *arg) {
    (void)arg;
    int found = 0;
    for (size_t j = 1; j < N && !found; j++)
        for (size_t i = 0; i < j; i++)
            if (A[i] + A[j] == 1)
                found = 1;
    sink = found;
}

enum { ALTERNATE, RANDOM, ALL_THEN };
static const char *ORDER[] = {"join, leave, join, leave, ...", "random: 60% joins, 40% leaves",
                              "all the joins, then all the leaves"};
#define OPS 1000000
static unsigned char JOIN[OPS];             /* the order of the operations, made before the timing: 1 is a join */
static TSQueue Q;

static long long make_order(int order) {
    long long size = 0, joins = 0;
    rng_seed(16);
    for (long t = 0; t < OPS; t++) {
        JOIN[t] = order == ALTERNATE ? t % 2 == 0
                : order == RANDOM ? size == 0 || rng_below(10) < 6
                : t < OPS / 2;
        size += JOIN[t] ? 1 : -1;
        joins += JOIN[t];
    }
    return joins;
}

static void run_queue(void *arg) {
    (void)arg;
    tq_free(&Q);
    long long x;
    for (long t = 0; t < OPS; t++) {
        if (JOIN[t])
            tq_join(&Q, t);
        else
            tq_leave(&Q, &x);
    }
}

int main(void) {
    printf("two numbers with a given sum, when no pair has it (n even values, an odd target)\n");
    printf("%8s %10s %7s %16s %7s\n", "n", "map (ms)", "ratio", "every pair (ms)", "ratio");
    double pm = 0, pe = 0;
    for (N = 2000; N <= 2048000; N *= 2) {     /* every pair only up to 32000: at 2048000 it would take minutes */
        A = cmalloc(N * sizeof *A);
        rng_seed(17);
        for (size_t k = 0; k < N; k++)
            A[k] = 2 * (long long)rng_below(1000000000) - 1000000000;
        double tm = best_of(9, by_map, NULL), te = N <= 32000 ? best_of(3, every_pair, NULL) : 0;
        char rm[16] = "", e[24] = "-", re[16] = "";
        if (pm > 0)
            snprintf(rm, sizeof rm, "%.2f", tm / pm);
        if (te > 0)
            snprintf(e, sizeof e, "%.1f", 1e3 * te);
        if (te > 0 && pe > 0)
            snprintf(re, sizeof re, "%.2f", te / pe);
        printf("%8zu %10.3f %7s %16s %7s\n", N, 1e3 * tm, rm, e, re);
        pm = tm;
        pe = te;
        cfree(A);
    }
    printf("\na queue made of two stacks, %d operations\n", OPS);
    printf("%-36s %8s %14s %16s %8s\n", "order", "joins", "moves a join", "most in 1 leave", "ns/op");
    for (int order = ALTERNATE; order <= ALL_THEN; order++) {
        long long joins = make_order(order);
        double t = best_of(3, run_queue, NULL);
        printf("%-36s %8lld %14.3f %16zu %8.1f\n", ORDER[order], joins, (double)Q.moves / (double)joins,
               Q.max_moves, 1e9 * t / OPS);
    }
    tq_free(&Q);
    return 0;
}
