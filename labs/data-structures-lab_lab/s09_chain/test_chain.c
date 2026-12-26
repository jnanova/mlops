/* test_chain.c: tests of chain.c (Session 9). */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "bench.h"
#include "rng.h"
#include "chain.h"

int main(void) {
    CHECK(fnv1a("") == 14695981039346656037ULL);          /* no bytes: the offset basis */
    CHECK(fnv1a("a") == 0xaf63dc4c8601ec8cULL);           /* the published test values of FNV-1a */
    CHECK(fnv1a("foobar") == 0x85944171f73967e8ULL);
    CHECK_INT(byte_sum("ab"), 195);
    CHECK(byte_sum("ab") == byte_sum("ba"));              /* why the sum is a poor hash */

    ChainTab t;
    heap_reset();
    CHECK_INT(ct_init(&t, 4, fnv1a), 0);
    CHECK(ct_find(&t, "cat") == NULL);
    CHECK_INT(ct_add(&t, "cat", 1), 1);
    CHECK_INT(ct_add(&t, "dog", 1), 1);
    CHECK_INT(ct_add(&t, "cat", 2), 3);
    CHECK(ct_find(&t, "cat") != NULL && *ct_find(&t, "cat") == 3);
    CHECK(ct_find(&t, "ca") == NULL);                     /* a prefix is a different key */
    CHECK_INT(t.n, 2);
    char key[16];
    for (int i = 0; i < 3; i++) {                         /* five keys in four buckets: the table grows to 8 */
        sprintf(key, "k%d", i);
        ct_add(&t, key, 1);
    }
    CHECK_INT(t.m, 8);
    CHECK_INT(t.resizes, 1);
    CHECK(ct_find(&t, "cat") != NULL && *ct_find(&t, "cat") == 3);   /* still there after the move */
    size_t hist[4];
    ct_chain_lengths(&t, hist, 3);
    CHECK_INT(hist[1] + 2 * hist[2] + 3 * hist[3], 5);     /* every key is in exactly one chain */
    ct_free(&t);
    CHECK_INT(heap_now, 0);                               /* entries, keys and buckets were all freed */

    /* 20000 random keys k0 .. k4999, compared with a count kept in an array */
    static long ref[5000];
    int bad = 0;
    ct_init(&t, 1, fnv1a);
    rng_seed(9);
    for (int i = 0; i < 20000; i++) {
        int k = (int)rng_below(5000);
        sprintf(key, "k%d", k);
        bad += ct_add(&t, key, 1) != ++ref[k];
    }
    size_t distinct = 0;
    for (int k = 0; k < 5000; k++) {
        sprintf(key, "k%d", k);
        long *c = ct_find(&t, key);
        bad += ref[k] ? (c == NULL || *c != ref[k]) : c != NULL;
        distinct += ref[k] > 0;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(t.n, distinct);
    CHECK(t.n <= t.m && t.m < 2 * t.n);                   /* the load factor is between 1/2 and 1 */
    CHECK_INT(t.m, 8192);                                 /* the same as chain.py */
    ct_free(&t);
    return report("test_chain");
}
