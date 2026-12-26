/* dedup.h: removing exact duplicates from a list of documents with a hash set, and (an extension) a Bloom filter
 * (Session 11). */
#ifndef DEDUP_H
#define DEDUP_H
#include <stddef.h>
#include <stdint.h>

/* keep[i] = 1 if lines[i] is the first line with its text, else 0. A set of the lines kept so far is an open-
 * addressing table of line numbers; lines are compared with strcmp only when their hashes are equal. Returns the
 * number of lines kept; *compares (if not NULL) gets the number of strcmp calls. */
size_t dedup(char *const *lines, size_t n, unsigned char *keep, long long *compares);

typedef struct {
    unsigned char *bits;                 /* m bits, 8 to a byte */
    size_t m;
    int k;                               /* the number of hash functions */
} Bloom;

int bloom_init(Bloom *b, size_t m, int k);   /* m bits, all 0; -1 if memory ran out */
void bloom_free(Bloom *b);
void bloom_add(Bloom *b, const char *s);
int bloom_test(const Bloom *b, const char *s);   /* 0: s was certainly never added; 1: s was probably added */
#endif
