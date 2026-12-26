/* stats.c: small statistics of an array of ints (Session 1). */
#include <stdlib.h>
#include <string.h>
#include "stats.h"

long long sum(const int *a, size_t n) {
    /* TODO 1.1: Add up the n elements in a long long */
    (void)a; (void)n;
    return 0;
}

int max_of(const int *a, size_t n) {
    /* TODO 1.2: Start from a[0] and keep the largest element seen so far */
    (void)n;
    return a[0];
}

size_t count_above(const int *a, size_t n, int t) {
    size_t c = 0;
    /* TODO 1.3: Fix the loop that AddressSanitizer reports */
    for (size_t i = 0; i <= n; i++)
        if (a[i] > t)
            c++;
    return c;
}

static int cmp_int(const void *x, const void *y) {
    int a = *(const int *)x, b = *(const int *)y;
    return (a > b) - (a < b);
}

int median_of(const int *a, size_t n) {
    int *b = malloc(n * sizeof *b);              /* sort a copy, so that a is not changed */
    if (b == NULL)
        abort();
    memcpy(b, a, n * sizeof *b);
    qsort(b, n, sizeof *b, cmp_int);
    int m = b[(n - 1) / 2];
    /* TODO 1.4: Fix the leak that valgrind reports */
    return m;
}
