/* lsort.h: sorting in linear time (Session 18). Neither sort compares two keys: counting sort counts how many times
 * each key occurs, and radix sort applies counting sort to one byte of the keys at a time. */
#ifndef LSORT_H
#define LSORT_H
#include <stddef.h>
#include <stdint.h>

typedef struct {
    int key;                             /* the sort key, from 0 to k-1 */
    int val;                             /* the rest of the record (here its position in the input) */
} Rec;

/* Sorts in[0..n-1] by key into out[0..n-1], stably: records with equal keys keep their order. Every key must be in
 * 0..k-1 (k >= 1). Time and memory O(n + k). Returns 0, or -1 if the count array could not be allocated. */
int counting_sort(const Rec *in, Rec *out, size_t n, int k);

/* Sorts a[0..n-1] with four passes of a stable counting sort on one byte of the keys each, the lowest byte first.
 * Uses a buffer of n keys. Returns 0, or -1 if the buffer could not be allocated. */
int radix_sort(uint32_t *a, size_t n);
#endif
