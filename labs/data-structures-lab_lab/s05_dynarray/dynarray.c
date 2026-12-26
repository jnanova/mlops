/* dynarray.c: a growable array of int (Session 5). */
#include "bench.h"
#include "dynarray.h"

void da_init(DynArray *d, Growth g, size_t add) {
    *d = (DynArray){NULL, 0, 0, g, add, 0, 0, 0, 0};
}

void da_free(DynArray *d) {
    cfree(d->data);
    d->data = NULL;
    d->n = d->cap = 0;
}

int da_get(const DynArray *d, size_t i, int *x) {
    /* TODO 5.1: Check the index against n, then read the element */
    (void)d; (void)i; (void)x;
    return -1;
}

int da_set(DynArray *d, size_t i, int x) {
    if (i >= d->n)
        return -1;
    d->data[i] = x;
    return 0;
}

/* Changes the capacity to newcap (at least n), counting the change. Returns -1 if memory ran out; then the array
 * is unchanged. */
static int resize(DynArray *d, size_t newcap) {
    /* TODO 5.2: Get a block of newcap elements (by realloc, or by a new block and a copy), and count the change */
    (void)d; (void)newcap;
    return -1;
}

int da_push(DynArray *d, int x) {
    /* TODO 5.3: When the array is full, grow it by the chosen rule; then store x */
    (void)d; (void)x; (void)resize;
    return -1;
}

int da_pop(DynArray *d, int *x) {
    /* TODO 5.4: Take the last element; halve the capacity when only a quarter of it is in use */
    (void)d; (void)x;
    return -1;
}
