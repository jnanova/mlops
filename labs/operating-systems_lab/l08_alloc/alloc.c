/* alloc.c: an allocator with an implicit free list and boundary tags (see alloc.h). */
#include "alloc.h"
#include "labutil.h"
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>

#define W 8                             /* the size of a header or a footer */
#define MIN_BLOCK 32                    /* header + footer + 16 bytes of payload */

int a_policy = FIRST_FIT;
static char *lo, *hi;                   /* the arena: [lo, hi) */
static char *first;                     /* the payload of the first block after the prologue */

/* The boundary tags. bp is always a block's payload address, as a_malloc returns it. */
static size_t get(const char *p) { return *(const size_t *)p; }
static void put(char *p, size_t v) { *(size_t *)p = v; }
static char *hdr(const char *bp) { return (char *)bp - W; }
static size_t size_of(const char *bp) { return get(hdr(bp)) & ~(size_t)15; }
static int is_alloc(const char *bp) { return (int)(get(hdr(bp)) & 1); }
static char *ftr(const char *bp) { return (char *)bp + size_of(bp) - 2 * W; }
static char *next_block(const char *bp) { return (char *)bp + size_of(bp); }
static char *prev_block(const char *bp) { return (char *)bp - (get((const char *)bp - 2 * W) & ~(size_t)15); }
static void set(char *bp, size_t size, int alloc) {     /* the header first: ftr() reads the size from it */
    put(hdr(bp), size | (size_t)alloc);
    put(ftr(bp), size | (size_t)alloc);
}

int a_init(size_t bytes) {
    bytes &= ~(size_t)15;
    if (lo != NULL)
        munmap(lo, (size_t)(hi - lo));
    lo = mmap(NULL, bytes, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (lo == MAP_FAILED) {
        lo = NULL;
        return -1;
    }
    hi = lo + bytes;
    put(lo, 0);                         /* padding, so that payloads are 16-aligned */
    put(lo + W, 16 | 1);                /* the prologue: an allocated block with no payload */
    put(lo + 2 * W, 16 | 1);
    first = lo + 4 * W;
    set(first, bytes - 4 * W, 0);       /* everything else is one free block */
    put(hi - W, 0 | 1);                 /* the epilogue: size 0, allocated */
    return 0;
}

size_t block_size_for(size_t n) {
    /* TODO 8.1: The payload plus header and footer, rounded up to a multiple of 16; never below MIN_BLOCK */
    (void)n;
    TODO("8.1");
}

static char *best_fit(size_t size) {
    /* TODO 8.6: Walk every block; keep the smallest free one that fits; stop early on an exact fit */
    (void)size;
    TODO("8.6");
}

void *a_find_fit(size_t size) {
    if (a_policy == BEST_FIT)
        return best_fit(size);
    /* TODO 8.2: First fit: walk the blocks from first to the epilogue (size 0); return the first free one that fits */
    (void)size;
    TODO("8.2");
}

/* Marks the free block bp allocated with size bytes, splitting off the rest as a free block if it is big enough. */
static void place(char *bp, size_t size) {
    size_t have = size_of(bp);
    /* TODO 8.3: If have - size is at least MIN_BLOCK, split: bp gets size, the rest a free block; else all of it */
    (void)have; (void)size;
    TODO("8.3");
}

void *a_malloc(size_t n) {
    if (n == 0 || lo == NULL || n > (size_t)(hi - lo))
        return NULL;
    size_t size = block_size_for(n);
    char *bp = a_find_fit(size);
    if (bp == NULL)
        return NULL;                    /* out of memory: no free block is big enough */
    place(bp, size);
    return bp;
}

/* Joins the free block bp with the free blocks on either side; returns the payload of the joined block. */
static char *coalesce(char *bp) {
    size_t size = size_of(bp);
    char *prev = prev_block(bp), *next = next_block(bp);
    /* TODO 8.4: Add the next block if it is free; add the previous one (and start from it) if it is free; set */
    (void)size; (void)prev; (void)next;
    TODO("8.4");
    return bp;
}

void a_free(void *p) {
    if (p == NULL)
        return;
    set(p, size_of(p), 0);
    coalesce(p);
}

void *a_realloc(void *p, size_t n) {
    if (p == NULL)
        return a_malloc(n);
    if (n == 0) {
        a_free(p);
        return NULL;
    }
    size_t size = block_size_for(n), have = size_of(p);
    /* TODO 8.5: Fits already: p. Next block free and big enough together: take it, place, p. Else malloc, copy, free */
    (void)size; (void)have;
    TODO("8.5");
}

int a_check(int verbose) {
    int bad = 0;
#define RULE(cond, ...) do { if (!(cond)) { bad++; if (verbose) { fprintf(stderr, "a_check: " __VA_ARGS__); \
                             fputc('\n', stderr); } } } while (0)
    if (lo == NULL)
        return 1;
    RULE(get(lo + W) == (16 | 1) && get(lo + 2 * W) == (16 | 1), "the prologue is damaged");
    size_t total = 0;
    int prev_free = 0;
    char *bp;
    for (bp = first; bp < hi && size_of(bp) > 0; bp = next_block(bp)) {
        size_t off = (size_t)(bp - lo);
        RULE(((uintptr_t)bp & 15) == 0, "block at %zu: payload not 16-aligned", off);
        RULE(size_of(bp) % 16 == 0 && size_of(bp) >= MIN_BLOCK, "block at %zu: bad size %zu", off, size_of(bp));
        if (bp + size_of(bp) > hi) {
            RULE(0, "block at %zu: runs past the end of the arena", off);
            return bad;
        }
        RULE(get(hdr(bp)) == get(ftr(bp)), "block at %zu: header and footer differ", off);
        RULE(!(prev_free && !is_alloc(bp)), "block at %zu: two free blocks side by side (not coalesced)", off);
        prev_free = !is_alloc(bp);
        total += size_of(bp);
    }
    RULE(bp == hi && get(hi - W) == (0 | 1), "the epilogue is not where it should be");
    RULE(total == (size_t)(hi - lo) - 4 * W, "the blocks add up to %zu bytes, not %zu", total,
         (size_t)(hi - lo) - 4 * W);
#undef RULE
    return bad;
}

void a_stats(struct a_stats *s) {
    memset(s, 0, sizeof *s);
    s->heap = (size_t)(hi - lo) - 4 * W;
    for (char *bp = first; size_of(bp) > 0; bp = next_block(bp))
        if (is_alloc(bp)) {
            s->n_alloc++;
            s->alloc_bytes += size_of(bp);
            s->extent = (size_t)(next_block(bp) - first);
        } else {
            s->n_free++;
            s->free_bytes += size_of(bp);
            if (size_of(bp) > s->largest_free)
                s->largest_free = size_of(bp);
        }
}

void a_dump(FILE *f) {
    fprintf(f, "offset,size,allocated\n");
    for (char *bp = first; size_of(bp) > 0; bp = next_block(bp))
        fprintf(f, "%zu,%zu,%d\n", (size_t)(hdr(bp) - lo), size_of(bp), is_alloc(bp));
}

const char *a_base(void) {
    return first;
}
