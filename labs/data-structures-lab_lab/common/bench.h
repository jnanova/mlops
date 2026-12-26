/* bench.h: timing and memory counting for the lab (C11, POSIX, header only).
 *
 *   double now(void)                  seconds from a monotonic clock (for differences only)
 *   double best_of(int reps, void (*f)(void *), void *arg)
 *                                     runs f(arg) reps times and returns the median time in seconds
 *   void *cmalloc(size_t n), *ccalloc(size_t k, size_t n), *crealloc(void *p, size_t n); void cfree(void *p)
 *                                     malloc, calloc, realloc and free that count the bytes in use:
 *   heap_now, heap_peak, heap_calls   bytes in use now, the most ever in use, and the number of allocations
 *   void heap_reset(void)             sets heap_peak to heap_now and heap_calls to 0
 * Each block counted by cmalloc carries a hidden header (sizeof(max_align_t) bytes, 32 on x86-64 Linux) that is
 * not counted, so the counts are the bytes that the program asked for, the same on every machine. The counters
 * live in labcommon.c, so that every file of a program counts into the same ones. clock_gettime needs
 * _POSIX_C_SOURCE, which lab.mk defines on the command line.
 */
#ifndef BENCH_H
#define BENCH_H
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static inline double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (double)t.tv_sec + 1e-9 * (double)t.tv_nsec;
}

static int cmp_double_(const void *a, const void *b) {
    double x = *(const double *)a, y = *(const double *)b;
    return (x > y) - (x < y);
}

static inline double best_of(int reps, void (*f)(void *), void *arg) {
    double t[64];
    void (*volatile call)(void *) = f;   /* through a volatile pointer: the compiler cannot inline f, see what it
                                            does, and move its work out of the timed region */
    if (reps > 64) reps = 64;
    for (int i = 0; i < reps; i++) {
        double t0 = now();
        call(arg);
        t[i] = now() - t0;
    }
    qsort(t, (size_t)reps, sizeof t[0], cmp_double_);
    return t[reps / 2];
}

extern size_t heap_now, heap_peak, heap_calls;     /* defined in labcommon.c, which every program links */

typedef union { size_t n; max_align_t align_; } cblock_;   /* the hidden header */

static inline void *cmalloc(size_t n) {
    cblock_ *b = malloc(sizeof(cblock_) + n);
    if (b == NULL) return NULL;
    b->n = n;
    heap_now += n; heap_calls++;
    if (heap_now > heap_peak) heap_peak = heap_now;
    return b + 1;
}

static inline void *ccalloc(size_t k, size_t n) {
    void *p = cmalloc(k * n);
    if (p) memset(p, 0, k * n);
    return p;
}

static inline void cfree(void *p) {
    if (p == NULL) return;
    cblock_ *b = (cblock_ *)p - 1;
    heap_now -= b->n;
    free(b);
}

static inline void *crealloc(void *p, size_t n) {
    if (p == NULL) return cmalloc(n);
    cblock_ *b = (cblock_ *)p - 1;
    size_t old = b->n;
    cblock_ *nb = realloc(b, sizeof(cblock_) + n);
    if (nb == NULL) return NULL;
    nb->n = n;
    heap_now = heap_now - old + n; heap_calls++;
    if (heap_now > heap_peak) heap_peak = heap_now;
    return nb + 1;
}

static inline void heap_reset(void) { heap_peak = heap_now; heap_calls = 0; }
#endif
