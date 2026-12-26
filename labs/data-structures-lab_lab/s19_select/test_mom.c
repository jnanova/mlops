/* test_mom.c: tests of mom.c, the median of medians (Session 19, an extension). It uses no random pivots, so the
 * comparisons depend only on the keys; test_mom.py makes the same keys and must count the same comparisons. */
#include <stdio.h>
#include <stdlib.h>
#include "labtest.h"
#include "rng.h"
#include "mom.h"

static int cmp_int(const void *p, const void *q) {
    int x = *(const int *)p, y = *(const int *)q;
    return (x > y) - (x < y);
}

static int split_at(const int *a, size_t n, size_t k) {
    for (size_t i = 0; i < n; i++)
        if ((i < k && a[i] > a[k]) || (i > k && a[i] < a[k]))
            return 0;
    return 1;
}

int main(void) {
    long long c = 0;

    /* the 11 keys of Lecture 28, every rank */
    int A[] = {12, 3, 17, 8, 34, 25, 1, 9, 20, 15, 6}, S[11], b[1000];
    memcpy(S, A, sizeof A);
    qsort(S, 11, sizeof S[0], cmp_int);
    int ok = 1;
    for (size_t k = 0; k < 11; k++) {
        memcpy(b, A, sizeof A);
        ok &= mom_select(b, 0, 11, k, &c) == S[k] && split_at(b, 11, k);
    }
    CHECK(ok);
    CHECK_INT(c, 459);

    /* 1000 random keys (seed 58) and 1000 keys from 0 to 9 (seed 59), against qsort */
    int k1[1000], s1[1000];
    size_t ranks[] = {0, 1, 250, 500, 998, 999}, ranks2[] = {0, 99, 500, 999};
    rng_seed(58);
    for (int i = 0; i < 1000; i++)
        k1[i] = (int)rng_below(1000000);
    memcpy(s1, k1, sizeof k1);
    qsort(s1, 1000, sizeof s1[0], cmp_int);
    c = 0;
    ok = 1;
    for (int j = 0; j < 6; j++) {
        memcpy(b, k1, sizeof k1);
        ok &= mom_select(b, 0, 1000, ranks[j], &c) == s1[ranks[j]] && split_at(b, 1000, ranks[j]);
    }
    CHECK(ok);
    CHECK_INT(c, 54919);
    rng_seed(59);
    for (int i = 0; i < 1000; i++)
        k1[i] = (int)rng_below(10);
    memcpy(s1, k1, sizeof k1);
    qsort(s1, 1000, sizeof s1[0], cmp_int);
    c = 0;
    ok = 1;
    for (int j = 0; j < 4; j++) {
        memcpy(b, k1, sizeof k1);
        ok &= mom_select(b, 0, 1000, ranks2[j], &c) == s1[ranks2[j]];
    }
    CHECK(ok);
    CHECK_INT(c, 21803);

    /* the median of 1000 equal keys, of 0 .. 999 and of 999 .. 0 */
    for (int i = 0; i < 1000; i++)
        b[i] = 5;
    c = 0;
    CHECK_INT(mom_select(b, 0, 1000, 500, &c), 5);
    CHECK_INT(c, 3495);
    for (int i = 0; i < 1000; i++)
        b[i] = i;
    c = 0;
    CHECK_INT(mom_select(b, 0, 1000, 500, &c), 500);
    CHECK_INT(c, 7792);
    for (int i = 0; i < 1000; i++)
        b[i] = 999 - i;
    c = 0;
    CHECK_INT(mom_select(b, 0, 1000, 500, &c), 500);
    CHECK_INT(c, 8843);

    /* 500 short arrays (seed 60), half of them with small keys, one rank each, against qsort */
    rng_seed(60);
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
        bad += mom_select(b, 0, n, k, &c) != s1[k] || !split_at(b, n, k);
        total += c;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 54749);
    return report("test_mom");
}
