/* chain.c: a hash table of strings with separate chaining (Session 9). */
#include <string.h>
#include "bench.h"
#include "chain.h"

uint64_t fnv1a(const char *s) {
    /* TODO 9.1: Start from the offset basis; for each byte, xor it in and multiply by the FNV prime (mod 2^64) */
    (void)s;
    return 0;
}

uint64_t byte_sum(const char *s) {
    uint64_t h = 0;
    for (const unsigned char *p = (const unsigned char *)s; *p != '\0'; p++)
        h += *p;
    return h;
}

int ct_init(ChainTab *t, size_t m, HashFn h) {
    *t = (ChainTab){ccalloc(m, sizeof(Entry *)), m, 0, h, 0, 0};
    return t->bucket == NULL ? -1 : 0;
}

void ct_free(ChainTab *t) {
    for (size_t i = 0; i < t->m; i++) {
        Entry *e = t->bucket[i];
        while (e != NULL) {
            Entry *next = e->next;
            cfree(e->key);
            cfree(e);
            e = next;
        }
    }
    cfree(t->bucket);
    t->bucket = NULL;
    t->m = t->n = 0;
}

long *ct_find(ChainTab *t, const char *key) {
    /* TODO 9.2: Hash the key to a bucket and walk its chain, comparing keys with strcmp */
    (void)t; (void)key;
    return NULL;
}

/* Moves every entry into a new array of 2m buckets. The entries themselves are not copied: only their links
 * change, so the keys and counts stay where they are. */
static int grow(ChainTab *t) {
    /* TODO 9.3: Allocate 2m empty buckets, move each entry to the front of its new chain, free the old array */
    (void)t;
    return -1;
}

long ct_add(ChainTab *t, const char *key, long by) {
    long *c = ct_find(t, key);
    if (c == NULL) {
        /* TODO 9.4: A new key: make an entry with a copy of the key and count 0 at the front of its chain; grow if n > m */
        (void)grow;
        return -1;
    }
    *c += by;
    return *c;
}

size_t ct_chain_lengths(const ChainTab *t, size_t *hist, size_t maxlen) {
    size_t longest = 0;
    memset(hist, 0, (maxlen + 1) * sizeof *hist);
    for (size_t i = 0; i < t->m; i++) {
        size_t len = 0;
        for (const Entry *e = t->bucket[i]; e != NULL; e = e->next)
            len++;
        hist[len < maxlen ? len : maxlen]++;
        if (len > longest)
            longest = len;
    }
    return longest;
}
