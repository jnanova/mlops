/* dynarray.h: a growable array of int (Session 5). The memory is allocated with cmalloc and crealloc (bench.h), so
 * that the bytes in use can be counted. */
#ifndef DYNARRAY_H
#define DYNARRAY_H
#include <stddef.h>

typedef enum { GROW_DOUBLE, GROW_ADD } Growth;

typedef struct {
    int *data;              /* the elements data[0 .. n-1]; room for cap of them */
    size_t n, cap;
    Growth growth;          /* how the capacity grows: doubling, or adding the constant add */
    size_t add;
    long long grows;        /* how many times the capacity changed (grew or shrank) */
    long long copies;       /* the elements that those changes had to copy: n at each change */
    long long moved;        /* how many of the changes moved the block to a new address */
    int always_move;        /* 0: change the capacity with realloc; 1: always take a new block, copy, free the old */
} DynArray;

void da_init(DynArray *d, Growth g, size_t add);   /* an empty array with no memory yet, using realloc */
void da_free(DynArray *d);                         /* frees the memory; the array is empty again */

int da_get(const DynArray *d, size_t i, int *x);   /* *x = element i; -1 if i is out of range, else 0 */
int da_set(DynArray *d, size_t i, int x);          /* element i = x; -1 if i is out of range, else 0 */
int da_push(DynArray *d, int x);                   /* adds x at the end; -1 if memory ran out, else 0 */
int da_pop(DynArray *d, int *x);                   /* removes the last element into *x; -1 if empty, else 0 */
#endif
