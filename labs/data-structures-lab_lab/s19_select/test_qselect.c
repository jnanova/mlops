/* test_qselect.c: tests of qselect.c (Session 19). The random tests use the same seeds as test_qselect.py and must
 * count the same comparisons. */
#include <stdio.h>
#include <stdlib.h>
#include "labtest.h"
#include "rng.h"
#include "qselect.h"

static int cmp_int(const void *p, const void *q) {
    int x = *(const int *)p, y = *(const int *)q;
    return (x > y) - (x < y);
}

/* a[0..k-1] <= a[k] <= a[k+1..n-1]: what quickselect promises besides the key */
static int split_at(const int *a, size_t n, size_t k) {
    for (size_t i = 0; i < n; i++)
        if ((i < k && a[i] > a[k]) || (i > k && a[i] < a[k]))
            return 0;
    return 1;
}

int main(void) {
    long long c = 0;

    /* the nearest-rank rule */
    CHECK_INT(pct_rank(5000, 200000), 99999);
    CHECK_INT(pct_rank(9900, 200000), 197999);
    CHECK_INT(pct_rank(9990, 200000), 199799);
    CHECK_INT(pct_rank(0, 5), 0);
    CHECK_INT(pct_rank(10000, 5), 4);
    CHECK_INT(pct_rank(5000, 1), 0);
    CHECK_INT(pct_rank(2500, 10), 2);
    CHECK_INT(pct_rank(9000, 10), 8);

    /* the 11 keys of Lecture 28, every rank (pivots from seed 54) */
    int A[] = {12, 3, 17, 8, 34, 25, 1, 9, 20, 15, 6}, S[11], b[1000];
    memcpy(S, A, sizeof A);
    qsort(S, 11, sizeof S[0], cmp_int);
    rng_seed(54);
    int ok = 1;
    for (size_t k = 0; k < 11; k++) {
        memcpy(b, A, sizeof A);
        ok &= quickselect(b, 11, k, &c) == S[k] && split_at(b, 11, k);
    }
    CHECK(ok);
    CHECK_INT(c, 203);

    /* 1000 random keys (seed 55): six ranks, against qsort */
    int k1[1000], s1[1000];
    size_t ranks[] = {0, 1, 250, 500, 998, 999};
    rng_seed(55);
    for (int i = 0; i < 1000; i++)
        k1[i] = (int)rng_below(1000000);
    memcpy(s1, k1, sizeof k1);
    qsort(s1, 1000, sizeof s1[0], cmp_int);
    c = 0;
    ok = 1;
    for (int j = 0; j < 6; j++) {
        memcpy(b, k1, sizeof k1);
        ok &= quickselect(b, 1000, ranks[j], &c) == s1[ranks[j]] && split_at(b, 1000, ranks[j]);
    }
    CHECK(ok);
    CHECK_INT(c, 14294);

    /* 1000 keys from 0 to 9 (seed 56): many equal keys */
    size_t ranks2[] = {0, 99, 500, 999};
    rng_seed(56);
    for (int i = 0; i < 1000; i++)
        k1[i] = (int)rng_below(10);
    memcpy(s1, k1, sizeof k1);
    qsort(s1, 1000, sizeof s1[0], cmp_int);
    c = 0;
    ok = 1;
    for (int j = 0; j < 4; j++) {
        memcpy(b, k1, sizeof k1);
        ok &= quickselect(b, 1000, ranks2[j], &c) == s1[ranks2[j]];
    }
    CHECK(ok);
    CHECK_INT(c, 15917);
    c = 0;
    ok = 1;
    for (int j = 0; j < 4; j++) {                       /* the same ranks with three-way partitioning */
        memcpy(b, k1, sizeof k1);
        ok &= quickselect3(b, 1000, ranks2[j], &c) == s1[ranks2[j]] && split_at(b, 1000, ranks2[j]);
    }
    CHECK(ok);
    CHECK_INT(c, 8607);

    /* the median of 1000 equal keys: Lomuto's partition moves the pivot only one place a time, three-way is done
     * in one pass */
    for (int i = 0; i < 1000; i++)
        b[i] = 5;
    c = 0;
    CHECK_INT(quickselect(b, 1000, 500, &c), 5);
    CHECK_INT(c, 374750);
    c = 0;
    CHECK_INT(quickselect3(b, 1000, 500, &c), 5);
    CHECK_INT(c, 2000);

    /* percentiles of 1 .. 1000 in a random order (seed 57); x must not change */
    unsigned bp[] = {5000, 9000, 9900, 9990};
    int out[4];
    for (int i = 0; i < 1000; i++)
        k1[i] = i + 1;
    rng_seed(57);
    for (size_t i = 999; i > 0; i--) {                  /* Fisher-Yates, as Rng.shuffle of rng.py */
        size_t j = rng_below(i + 1);
        int t = k1[i];
        k1[i] = k1[j];
        k1[j] = t;
    }
    memcpy(s1, k1, sizeof k1);
    c = 0;
    CHECK_INT(percentiles(k1, 1000, bp, 4, out, &c), 0);
    CHECK_INT(out[0], 500);
    CHECK_INT(out[1], 900);
    CHECK_INT(out[2], 990);
    CHECK_INT(out[3], 999);
    CHECK(memcmp(k1, s1, sizeof k1) == 0);
    CHECK_INT(c, 10184);

    /* one key: every percentile is that key, with no comparison */
    unsigned bp1[] = {0, 5000, 9990, 10000};
    int one[] = {7};
    c = 0;
    percentiles(one, 1, bp1, 4, out, &c);
    CHECK(out[0] == 7 && out[1] == 7 && out[2] == 7 && out[3] == 7);
    CHECK_INT(c, 0);

    /* 500 short arrays (seed 61), half of them with small keys, one rank each, against qsort */
    rng_seed(61);
    int bad = 0;
    long long total = 0;
    for (int t = 0; t < 500; t++) {
        size_t n = 1 + rng_below(40);
        int m = t % 2 ? 1 + (int)rng_below(8) : 1000;
        for (size_t i = 0; i < n; i++)
            k1[i] = (int)rng_below((uint64_t)m);
        size_t k = rng_below(n);
        memcpy(s1, k1, n * sizeof k1[0]);
        qsort(s1, n, sizeof s1[0], cmp_int);
        memcpy(b, k1, n * sizeof k1[0]);
        c = 0;
        int v = quickselect(b, n, k, &c);
        bad += v != s1[k] || !split_at(b, n, k);
        total += c;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 30336);

    /* the same with three-way partitioning (seed 62) */
    rng_seed(62);
    bad = 0;
    total = 0;
    for (int t = 0; t < 500; t++) {
        size_t n = 1 + rng_below(40);
        int m = t % 2 ? 1 + (int)rng_below(8) : 1000;
        for (size_t i = 0; i < n; i++)
            k1[i] = (int)rng_below((uint64_t)m);
        size_t k = rng_below(n);
        memcpy(s1, k1, n * sizeof k1[0]);
        qsort(s1, n, sizeof s1[0], cmp_int);
        memcpy(b, k1, n * sizeof k1[0]);
        c = 0;
        int v = quickselect3(b, n, k, &c);
        bad += v != s1[k] || !split_at(b, n, k);
        total += c;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 32045);
    return report("test_qselect");
}
