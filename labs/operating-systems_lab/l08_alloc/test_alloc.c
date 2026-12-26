/* test_alloc.c: the tests of Lab 8 (steps 8.1 to 8.6), in order. Each test starts from a fresh arena. */
#include "alloc.h"
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "labtest.h"

#define ARENA (1 << 20)

static void test_size(void) {
    SECTION("8.1 block_size_for");
    CHECK_INT(block_size_for(1), 32);
    CHECK_INT(block_size_for(16), 32);
    CHECK_INT(block_size_for(17), 48);
    CHECK_INT(block_size_for(32), 48);
    CHECK_INT(block_size_for(100), 128);        /* 100 + 16 = 116, rounded up to 128 */
    CHECK_INT(block_size_for(112), 128);
    CHECK_INT(block_size_for(113), 144);
}

static void test_first_fit(void) {
    SECTION("8.2 a_find_fit");
    a_init(ARENA);
    struct a_stats s;
    a_stats(&s);
    char *bp = a_find_fit(32);
    CHECK(bp != NULL && ((uintptr_t)bp & 15) == 0);
    CHECK(a_find_fit(s.heap) == bp);            /* the one free block is exactly the whole heap */
    CHECK(a_find_fit(s.heap + 16) == NULL);
}

static void test_malloc(void) {
    SECTION("8.3 a_malloc (place)");
    a_init(ARENA);
    char *a = a_malloc(100), *b = a_malloc(1), *c = a_malloc(5000);
    CHECK(a && b && c);
    CHECK((((uintptr_t)a | (uintptr_t)b | (uintptr_t)c) & 15) == 0);
    CHECK_INT(b - a, 128);                      /* a's block is 128 bytes, and b's comes right after it */
    CHECK_INT(c - b, 32);
    CHECK_INT(a_check(1), 0);
    struct a_stats s;
    a_stats(&s);
    CHECK(s.n_alloc == 3 && s.n_free == 1 && s.alloc_bytes == 128 + 32 + 5024);
    static char *p[2000];                       /* many small blocks, each filled with its own byte */
    for (int i = 0; i < 2000; i++) {
        p[i] = a_malloc((size_t)(1 + i % 200));
        memset(p[i], i % 251, (size_t)(1 + i % 200));
    }
    int intact = 1;
    for (int i = 0; i < 2000; i++)
        for (int j = 0; j < 1 + i % 200; j++)
            intact &= (unsigned char)p[i][j] == i % 251;
    CHECK(intact);                              /* no block overlaps another */
    CHECK_INT(a_check(1), 0);
    CHECK(a_malloc(ARENA) == NULL);             /* more than there is */
    CHECK(a_malloc(0) == NULL);
}

static void test_free(void) {
    SECTION("8.4 a_free (coalesce)");
    a_init(ARENA);
    struct a_stats s0, s;
    a_stats(&s0);
    char *a = a_malloc(64), *b = a_malloc(64), *c = a_malloc(64), *d = a_malloc(64);
    a_free(a);
    a_free(c);                                  /* two free blocks, not side by side */
    a_stats(&s);
    CHECK_INT(s.n_free, 3);                     /* a, c and the rest of the arena */
    a_free(b);                                  /* joins a, b and c into one */
    a_stats(&s);
    CHECK_INT(s.n_free, 2);
    CHECK_INT(s.largest_free, s0.heap - 4 * 80);    /* the rest of the arena, beyond d */
    CHECK_INT(a_check(1), 0);
    a_free(d);                                  /* joins with both neighbours: the heap is whole again */
    a_stats(&s);
    CHECK(s.n_free == 1 && s.largest_free == s0.heap && s.n_alloc == 0);
    CHECK_INT(a_check(1), 0);
    static char *p[3000];
    srand(401);
    for (int round = 0; round < 3; round++) {   /* random allocations and frees; at the end, all freed */
        for (int i = 0; i < 3000; i++)
            p[i] = a_malloc((size_t)(1 + rand() % 300));
        for (int i = 0; i < 3000; i += 2)
            a_free(p[i]);
        for (int i = 1; i < 3000; i += 2)
            a_free(p[i]);
    }
    a_stats(&s);
    CHECK(s.n_free == 1 && s.largest_free == s0.heap);
    CHECK_INT(a_check(1), 0);
}

static void test_realloc(void) {
    SECTION("8.5 a_realloc");
    a_init(ARENA);
    char *a = a_malloc(40), *b = a_malloc(40);
    memcpy(a, "0123456789012345678901234567890123456789", 40);
    CHECK(a_realloc(a, 20) == a);               /* smaller: the same block */
    a_free(b);                                  /* the block after a is free now */
    char *a2 = a_realloc(a, 200);
    CHECK(a2 == a);                             /* grown in place, into the free block after it */
    CHECK(memcmp(a2, "0123456789012345678901234567890123456789", 40) == 0);
    char *c = a_malloc(16);                     /* c now sits right after a */
    CHECK(c == a + 224);
    char *a3 = a_realloc(a2, 1000);             /* cannot grow in place: moved */
    CHECK(a3 != a2 && a3 != NULL);
    CHECK(memcmp(a3, "0123456789012345678901234567890123456789", 40) == 0);
    CHECK_INT(a_check(1), 0);
    char *d = a_realloc(NULL, 50);              /* like a_malloc */
    CHECK(d != NULL);
    CHECK(a_realloc(d, 0) == NULL);             /* like a_free */
    a_free(a3);
    a_free(c);
    struct a_stats s;
    a_stats(&s);
    CHECK_INT(s.n_alloc, 0);
    CHECK_INT(a_check(1), 0);
}

static void test_best_fit(void) {
    SECTION("8.6 best fit");
    a_init(ARENA);
    char *big = a_malloc(240), *x = a_malloc(16), *small = a_malloc(48), *y = a_malloc(16);
    a_free(big);                                /* free blocks of 256 and of 64 bytes, in that order */
    a_free(small);
    a_policy = FIRST_FIT;
    CHECK(a_find_fit(64) == big);               /* first fit takes the first: the big one */
    a_policy = BEST_FIT;
    CHECK(a_find_fit(64) == small);             /* best fit takes the smallest that fits */
    CHECK(a_find_fit(48) == small);
    CHECK(a_find_fit(100) == big);
    CHECK(a_malloc(48) == small);
    CHECK_INT(a_check(1), 0);
    a_policy = FIRST_FIT;
    (void)x;
    (void)y;
}

int main(void) {
    test_size();
    test_first_fit();
    test_malloc();
    test_free();
    test_realloc();
    test_best_fit();
    return report("test_alloc");
}
