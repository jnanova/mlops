/* sched.c: interval scheduling by earliest finish time (Session 21). */
#include <limits.h>
#include <stdlib.h>
#include "sched.h"

static int by_end(const void *x, const void *y) {
    const Request *a = x, *b = y;
    if (a->end != b->end)
        return (a->end > b->end) - (a->end < b->end);
    if (a->start != b->start)
        return (a->start > b->start) - (a->start < b->start);
    return (a->id > b->id) - (a->id < b->id);
}

size_t schedule(Request *r, size_t n, int *out) {
    qsort(r, n, sizeof *r, by_end);
    size_t k = 0;
    /* TODO 21.1: Take each request, in order of end, that starts at or after the end of the last one taken */
    (void)out;
    return k;
}

/* The largest number of requests of r[i..n-1] that can be added to a schedule whose last request ends at last;
 * r is sorted by start, so a request that starts before last is skipped, and the search takes it or leaves it. */
static size_t best_from(const Request *r, size_t n, size_t i, int last) {
    while (i < n && r[i].start < last)
        i++;
    if (i == n)
        return 0;
    size_t take = 1 + best_from(r, n, i + 1, r[i].end);
    size_t skip = best_from(r, n, i + 1, last);
    return take > skip ? take : skip;
}

static int by_start(const void *x, const void *y) {
    const Request *a = x, *b = y;
    return (a->start > b->start) - (a->start < b->start);
}

size_t schedule_brute(const Request *r, size_t n) {
    Request s[25];
    if (n > 25)
        return 0;
    for (size_t i = 0; i < n; i++)
        s[i] = r[i];
    qsort(s, n, sizeof *s, by_start);
    return best_from(s, n, 0, INT_MIN);
}
