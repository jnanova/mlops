/* stats.h: small statistics of an array of ints (Session 1). */
#ifndef STATS_H
#define STATS_H
#include <stddef.h>

long long sum(const int *a, size_t n);                 /* a[0] + ... + a[n-1]; 0 when n == 0 */
int max_of(const int *a, size_t n);                    /* the largest element; needs n >= 1 */
size_t count_above(const int *a, size_t n, int t);     /* how many elements are greater than t */
int median_of(const int *a, size_t n);                 /* the median (the lower one when n is even); needs n >= 1;
                                                          a is not changed */
#endif
