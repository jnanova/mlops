/* test_lru.c: tests of lru.c (Session 11). */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "bench.h"
#include "rng.h"
#include "lru.h"

/* The keys of the cache from the most to the least recently used, such as "c a". */
static const char *order(const Lru *c) {
    static char buf[1024];
    buf[0] = '\0';
    for (const LNode *p = c->sent.next; p != &c->sent; p = p->next) {
        if (buf[0]) strcat(buf, " ");
        strcat(buf, p->key);
    }
    return buf;
}

int main(void) {
    Lru c;
    heap_reset();
    CHECK_INT(lru_init(&c, 2), 0);
    const char *req[] = {"a", "b", "a", "c", "b", "c", "a"};
    int got[7];
    for (int i = 0; i < 7; i++)
        got[i] = lru_access(&c, req[i]);
    int want[] = {0, 0, 1, 0, 0, 1, 0};
    CHECK(memcmp(got, want, sizeof want) == 0);
    CHECK_STR(order(&c), "a c");
    CHECK_INT(c.hits, 2);
    CHECK_INT(c.misses, 5);
    CHECK_INT(c.n, 2);
    lru_free(&c);
    CHECK_INT(heap_now, 0);

    /* 20000 requests for k0 .. k199 with a cache of 50, against a simple list kept in an array */
    static char ref[50][LRU_KEY];
    int n = 0, refhits = 0;
    lru_init(&c, 50);
    rng_seed(11);
    char key[LRU_KEY];
    for (int t = 0; t < 20000; t++) {
        snprintf(key, sizeof key, "k%d", (int)rng_below(200));
        lru_access(&c, key);
        int i = 0;
        while (i < n && strcmp(ref[i], key) != 0)
            i++;
        if (i < n) refhits++;
        else if (n < 50) n++;
        else i = 49;                                   /* evict the last */
        memmove(ref[1], ref[0], (size_t)(i < n ? i : n - 1) * LRU_KEY);
        strcpy(ref[0], key);
    }
    CHECK_INT(c.hits, refhits);
    CHECK_INT(c.hits, 5000);                           /* the same as lru.py */
    int same = 1, i = 0;
    for (const LNode *p = c.sent.next; p != &c.sent; p = p->next, i++)
        same &= strcmp(p->key, ref[i]) == 0;
    CHECK(same && i == 50);
    for (size_t b = 0; b < c.m; b++)                   /* every node is in the chain of its own bucket */
        for (const LNode *p = c.bucket[b]; p != NULL; p = p->chain)
            same &= (fnv1a(p->key) & (c.m - 1)) == b;
    CHECK(same);
    lru_free(&c);
    CHECK_INT(heap_now, 0);
    return report("test_lru");
}
