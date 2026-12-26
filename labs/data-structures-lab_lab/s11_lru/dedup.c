/* dedup.c: exact duplicates with a hash set, and a Bloom filter (Session 11). */
#include <string.h>
#include "bench.h"
#include "dedup.h"

static uint64_t hash64(const char *s) {          /* FNV-1a, as in Session 9 */
    uint64_t h = 14695981039346656037ULL;
    for (const unsigned char *p = (const unsigned char *)s; *p != '\0'; p++) {
        h ^= *p;
        h *= 1099511628211ULL;
    }
    return h;
}

size_t dedup(char *const *lines, size_t n, unsigned char *keep, long long *compares) {
    size_t m = 2;
    while (m < 2 * n)
        m *= 2;                                  /* load at most 1/2 */
    size_t *set = ccalloc(m, sizeof *set);       /* 0: empty; i + 1: line i */
    uint64_t *h = cmalloc((n + 1) * sizeof *h);  /* the hash of each line, computed once */
    size_t kept = 0;
    long long cmp = 0;
    /* TODO 11.4: For each line: probe the set from its home slot; a line with an equal hash and text is a duplicate */
    (void)lines; (void)keep; (void)hash64;
    cfree(h);
    cfree(set);
    if (compares != NULL)
        *compares = cmp;
    return kept;
}

int bloom_init(Bloom *b, size_t m, int k) {
    b->bits = ccalloc((m + 7) / 8, 1);
    b->m = m;
    b->k = k;
    return b->bits == NULL ? -1 : 0;
}

void bloom_free(Bloom *b) {
    cfree(b->bits);
    b->bits = NULL;
}

/* The i-th bit position of s: (h1 + i h2) mod m, with h1 and h2 the two halves of one 64-bit hash (h2 odd). */
static size_t bit_of(const Bloom *b, uint64_t h, int i) {
    uint64_t h1 = h & 0xFFFFFFFFu, h2 = (h >> 32) | 1;
    return (size_t)((h1 + (uint64_t)i * h2) % b->m);
}

void bloom_add(Bloom *b, const char *s) {
    /* TODO 11.5: (extension) Set the k bits of s */
    (void)b; (void)s; (void)bit_of;
}

int bloom_test(const Bloom *b, const char *s) {
    /* TODO 11.6: (extension) s may have been added only if all its k bits are set */
    (void)b; (void)s;
    return 1;
}
