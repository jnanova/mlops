/* chain.h: a hash table of strings with separate chaining, used to count words (Session 9). Each key has a count.
 * Entries and keys are allocated with cmalloc (bench.h), so that the memory of the table can be counted. */
#ifndef CHAIN_H
#define CHAIN_H
#include <stddef.h>
#include <stdint.h>

typedef struct Entry {
    char *key;              /* a copy of the key, owned by the table */
    long count;
    struct Entry *next;     /* the next entry of the same chain */
} Entry;

typedef uint64_t (*HashFn)(const char *s);

typedef struct {
    Entry **bucket;         /* m chains; bucket[i] is the first entry of chain i, or NULL */
    size_t m, n;            /* buckets and keys: the load factor is n / m */
    HashFn hash;
    long long compares;     /* string comparisons made by find and add */
    long long resizes;
} ChainTab;

uint64_t fnv1a(const char *s);          /* the 64-bit FNV-1a hash of a string */
uint64_t byte_sum(const char *s);       /* a poor hash: the sum of the bytes */

int ct_init(ChainTab *t, size_t m, HashFn h);    /* m buckets (m >= 1); -1 if memory ran out */
void ct_free(ChainTab *t);
long *ct_find(ChainTab *t, const char *key);     /* the count of key, or NULL if key is not in the table */
/* Adds by to the count of key, inserting key with count 0 first if it is new; when the load factor goes above 1
 * the table doubles its buckets. Returns the new count, or -1 if memory ran out. */
long ct_add(ChainTab *t, const char *key, long by);
/* hist[j] = the number of chains of length j, for j = 0 .. maxlen (longer chains count as maxlen); returns the
 * length of the longest chain. */
size_t ct_chain_lengths(const ChainTab *t, size_t *hist, size_t maxlen);
#endif
