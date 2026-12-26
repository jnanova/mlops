/* lru.c: an LRU cache from a hash table and a doubly linked list (Session 11). */
#include <string.h>
#include "bench.h"
#include "lru.h"

uint64_t fnv1a(const char *s) {
    uint64_t h = 14695981039346656037ULL;
    for (const unsigned char *p = (const unsigned char *)s; *p != '\0'; p++) {
        h ^= *p;
        h *= 1099511628211ULL;
    }
    return h;
}

int lru_init(Lru *c, size_t cap) {
    size_t m = 1;
    while (m < 2 * cap)
        m *= 2;
    c->bucket = ccalloc(m, sizeof *c->bucket);
    c->m = m;
    c->sent.prev = c->sent.next = &c->sent;
    c->n = 0;
    c->cap = cap;
    c->hits = c->misses = 0;
    return c->bucket == NULL ? -1 : 0;
}

void lru_free(Lru *c) {
    LNode *p = c->sent.next;
    while (p != &c->sent) {
        LNode *next = p->next;
        cfree(p);
        p = next;
    }
    cfree(c->bucket);
    c->bucket = NULL;
}

static void unlink_node(LNode *p) {
    p->prev->next = p->next;
    p->next->prev = p->prev;
}

static void push_front(Lru *c, LNode *p) {
    /* TODO 11.1: Insert p just after the sentinel: it becomes the most recently used */
    (void)c; (void)p;
}

/* Removes the node with this key from its chain (it must be there). */
static void unchain(Lru *c, const char *key) {
    LNode **link = &c->bucket[fnv1a(key) & (c->m - 1)];
    while (strcmp((*link)->key, key) != 0)
        link = &(*link)->chain;
    *link = (*link)->chain;            /* the pointer-to-pointer walk of Session 6 */
}

int lru_access(Lru *c, const char *key) {
    size_t b = fnv1a(key) & (c->m - 1);
    LNode *p = c->bucket[b];
    while (p != NULL && strcmp(p->key, key) != 0)
        p = p->chain;
    /* TODO 11.2: A hit: count it and move the node to the front of the recency list */
    (void)unlink_node; (void)push_front;
    c->misses++;
    /* TODO 11.3: A miss: if full, evict the back node (unlink, unchain, reuse it); put the key at both fronts */
    (void)unchain; (void)b;
    return 0;
}
