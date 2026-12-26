/* alloc.h: a heap allocator of our own (Lab 8).
 *
 * The allocator works inside one arena of memory taken from the kernel with mmap. The arena is a row of blocks:
 *
 *     | header | payload ...                       | footer |      header and footer: 8 bytes each, holding
 *       8 B      what a_malloc returns (16-aligned)    8 B        the block's size, with bit 0 set if allocated
 *
 * A block's size counts the header and footer too; it is a multiple of 16, and at least 32. A prologue block at
 * the start and an epilogue header at the end (size 0) mark the ends of the row, so no walk falls off it.
 *
 *   a_init(bytes)            a new arena of bytes: one free block between the prologue and the epilogue  (given)
 *   block_size_for(n)        the size of the block that holds a payload of n bytes                       (step 8.1)
 *   a_find_fit(size)         a free block of at least size bytes: the first one, or the best one           (8.2)
 *   a_malloc(n)              finds a fit and places the block in it, splitting off what is left          (step 8.3)
 *   a_free(p)                frees the block and joins it with free neighbours                           (step 8.4)
 *   a_realloc(p, n)          resizes, in place when it can                                               (step 8.5)
 *   a_policy = BEST_FIT      a_find_fit then takes the smallest free block that fits                      (step 8.6)
 *   a_check(verbose)         the heap checker: the number of broken rules it finds (0 for a sound heap)  (given)
 *   a_stats(&s), a_dump(f)   counts of the blocks; every block as a line of CSV                          (given)
 *   a_base()                 the payload address of the first block: offsets in the heap are counted from it
 */
#ifndef ALLOC_H
#define ALLOC_H
#include <stddef.h>
#include <stdio.h>

enum { FIRST_FIT, BEST_FIT };
extern int a_policy;

struct a_stats {
    size_t heap;                /* the bytes the blocks can use: the arena less the prologue and epilogue */
    size_t n_alloc, n_free;     /* blocks */
    size_t alloc_bytes;         /* the bytes of the allocated blocks, headers and footers included */
    size_t free_bytes, largest_free;
    size_t extent;              /* how far into the arena the last allocated block ends */
};

int a_init(size_t bytes);
size_t block_size_for(size_t n);
void *a_find_fit(size_t size);
void *a_malloc(size_t n);
void a_free(void *p);
void *a_realloc(void *p, size_t n);
int a_check(int verbose);
void a_stats(struct a_stats *s);
void a_dump(FILE *f);
const char *a_base(void);
#endif
