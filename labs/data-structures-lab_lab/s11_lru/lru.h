/* lru.h: a least-recently-used (LRU) cache of string keys, made of a hash table and a doubly linked list with a
 * sentinel (Session 11). Every key in the cache has one node, which is in two structures at once: the chain of its
 * bucket in the hash table, and the recency list, most recently used first. */
#ifndef LRU_H
#define LRU_H
#include <stddef.h>
#include <stdint.h>

#define LRU_KEY 16

typedef struct LNode {
    char key[LRU_KEY];
    struct LNode *prev, *next;      /* the recency list */
    struct LNode *chain;            /* the next node of the same bucket */
} LNode;

typedef struct {
    LNode **bucket;                 /* m chains, m a power of 2 at least 2 * cap */
    size_t m;
    LNode sent;                     /* sent.next: the most recently used key; sent.prev: the least */
    size_t n, cap;
    long long hits, misses;
} Lru;

uint64_t fnv1a(const char *s);
int lru_init(Lru *c, size_t cap);       /* an empty cache for at most cap keys; -1 if memory ran out */
void lru_free(Lru *c);
/* One request for key (shorter than LRU_KEY): returns 1 for a hit, which makes key the most recently used; 0 for a
 * miss, which puts key in the cache as the most recently used, first evicting the least recently used key if the
 * cache is full; -1 if memory ran out. */
int lru_access(Lru *c, const char *key);
#endif
