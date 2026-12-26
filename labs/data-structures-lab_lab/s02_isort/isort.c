/* isort.c: insertion sort with counts (Session 2). */
#include "isort.h"
#include "rng.h"

void isort(int *a, size_t n, Counts *c) {
    Counts local = {0, 0};
    /* TODO 2.1: Insert a[i] into the sorted part a[0 .. i-1], counting comparisons and moves */
    (void)a; (void)n;
    if (c != NULL) {
        c->comparisons += local.comparisons;
        c->moves += local.moves;
    }
}

void make_input(int *a, size_t n, char kind, unsigned long long seed) {
    /* TODO 2.2: Fill the array for the three kinds of input */
    (void)a; (void)n; (void)kind; (void)seed;
}
