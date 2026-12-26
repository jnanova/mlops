/* isort.h: insertion sort with counts (Session 2). */
#ifndef ISORT_H
#define ISORT_H
#include <stddef.h>

typedef struct {
    long long comparisons;     /* comparisons of two elements */
    long long moves;           /* elements written into the array */
} Counts;

/* Sorts a[0 .. n-1] into increasing order; adds the work done to *c (c may be NULL). */
void isort(int *a, size_t n, Counts *c);

/* Fills a[0 .. n-1]: kind 's' sorted 0, 1, 2, ...; 'r' reversed n-1, ..., 0; 'x' random in 0 .. 999999 from
 * the lab's generator with the given seed. */
void make_input(int *a, size_t n, char kind, unsigned long long seed);
#endif
