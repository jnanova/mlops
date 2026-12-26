/* test_lsort.c: tests of lsort.c (Session 18). The random tests use the same seeds as test_lsort.py. */
#include <stdio.h>
#include <stdlib.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "lsort.h"

static int cmp_u32(const void *p, const void *q) {
    uint32_t x = *(const uint32_t *)p, y = *(const uint32_t *)q;
    return (x > y) - (x < y);
}

int main(void) {
    /* counting sort: the example of Lecture 27, with val = the position, so that the order of equal keys shows */
    int keys[] = {2, 5, 3, 0, 2, 3, 0, 3};
    Rec in[8], out[8];
    for (int i = 0; i < 8; i++)
        in[i] = (Rec){keys[i], i};
    CHECK_INT(counting_sort(in, out, 8, 6), 0);
    int wk[] = {0, 0, 2, 2, 3, 3, 3, 5}, wv[] = {3, 6, 0, 4, 2, 5, 7, 1};
    int ok = 1;
    for (int i = 0; i < 8; i++)
        ok &= out[i].key == wk[i] && out[i].val == wv[i];
    CHECK(ok);                                           /* sorted, and equal keys in their input order */
    CHECK_INT(heap_now, 0);                              /* the count array was freed */

    /* no records, one key value */
    CHECK_INT(counting_sort(in, out, 0, 1), 0);
    Rec one[3] = {{0, 7}, {0, 8}, {0, 9}}, o3[3];
    counting_sort(one, o3, 3, 1);
    CHECK(o3[0].val == 7 && o3[1].val == 8 && o3[2].val == 9);

    /* 2000 random records (seed 50), keys 0..99: sorted by key, and stable */
    static Rec r[2000], s[2000];
    rng_seed(50);
    for (int i = 0; i < 2000; i++)
        r[i] = (Rec){(int)rng_below(100), i};
    counting_sort(r, s, 2000, 100);
    int bad = 0;
    long long sum = 0;
    for (int i = 1; i < 2000; i++)
        bad += s[i - 1].key > s[i].key || (s[i - 1].key == s[i].key && s[i - 1].val > s[i].val);
    for (int i = 0; i < 2000; i++)
        sum += (long long)i * s[i].val;
    CHECK_INT(bad, 0);
    CHECK_INT(sum, 2008770571);                          /* the same in test_lsort.py */

    /* radix sort: small cases, then 5000 random 32-bit keys (seed 51) against qsort */
    uint32_t a[] = {0xC0FFEEu, 7, 0xFFFFFFFFu, 0, 256, 255, 0x01000000u, 7};
    uint32_t w[] = {0, 7, 7, 255, 256, 0xC0FFEEu, 0x01000000u, 0xFFFFFFFFu};
    CHECK_INT(radix_sort(a, 8), 0);
    CHECK(memcmp(a, w, sizeof a) == 0);
    CHECK_INT(radix_sort(a, 0), 0);
    CHECK_INT(heap_now, 0);
    static uint32_t b[5000], c[5000];
    rng_seed(51);
    for (int i = 0; i < 5000; i++)
        b[i] = c[i] = (uint32_t)(rng_next() >> 32);
    radix_sort(b, 5000);
    qsort(c, 5000, sizeof c[0], cmp_u32);
    CHECK(memcmp(b, c, sizeof b) == 0);
    CHECK_INT(b[2500], 2162963103);                      /* the median, the same in test_lsort.py */
    return report("test_lsort");
}
