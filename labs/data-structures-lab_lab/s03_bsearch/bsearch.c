/* bsearch.c: binary search in a sorted array (Session 3). */
#include "bsearch.h"

long long bs_probes = 0;

size_t lower_bound(const int *a, size_t n, int x) {
    /* TODO 3.1: Keep the answer in the half-open range [lo, hi) and halve it until it is one index */
    (void)a; (void)x;
    return n;
}

size_t upper_bound(const int *a, size_t n, int x) {
    /* TODO 3.2: The same loop, with one comparison changed */
    (void)a; (void)x;
    return n;
}

/* TODO 3.3: count_equal and contains from the two bounds */
size_t count_equal(const int *a, size_t n, int x) { (void)a; (void)n; (void)x; return 0; }
int contains(const int *a, size_t n, int x) { (void)a; (void)n; (void)x; return 0; }

size_t linear_lower(const int *a, size_t n, int x) {
    size_t i = 0;
    while (i < n && a[i] < x)
        i++;
    return i;
}
