/* test_quick.c: tests of quick.c (Session 17). The random tests use the same seeds as test_quick.py and must count
 * the same comparisons. */
#include <stdio.h>
#include <stdlib.h>
#include "labtest.h"
#include "rng.h"
#include "quick.h"

static int same(const int *a, const int *b, size_t n) {
    for (size_t i = 0; i < n; i++)
        if (a[i] != b[i])
            return 0;
    return 1;
}

static int cmp_int(const void *p, const void *q) {
    int x = *(const int *)p, y = *(const int *)q;
    return (x > y) - (x < y);
}

int main(void) {
    QStats st = {0, 0};

    /* Lomuto's partition: the example of Lecture 25 */
    int a1[] = {2, 8, 7, 1, 3, 5, 6, 4}, w1[] = {2, 1, 3, 4, 7, 5, 6, 8};
    CHECK_INT(lomuto(a1, 0, 8, &st), 3);
    CHECK(same(a1, w1, 8));
    CHECK_INT(st.compares, 7);
    int a2[] = {5, 9, 1};
    st = (QStats){0, 0};
    CHECK_INT(lomuto(a2, 1, 2, &st), 1);              /* a range of one key: no comparison */
    CHECK_INT(st.compares, 0);

    /* three-way partition: the example of Lecture 26 */
    int a3[] = {4, 7, 4, 2, 9, 4, 1, 7, 4, 3};
    size_t lt, gt;
    st = (QStats){0, 0};
    partition3(a3, 0, 10, 4, &lt, &gt, &st);
    CHECK_INT(lt, 3);
    CHECK_INT(gt, 7);
    int ok3 = 1;
    for (size_t i = 0; i < 10; i++)
        ok3 &= i < 3 ? a3[i] < 4 : i < 7 ? a3[i] == 4 : a3[i] > 4;
    CHECK(ok3);
    CHECK_INT(st.compares, 17);

    /* sorted and reversed input with the last key as pivot: n(n-1)/2 comparisons and depth n */
    int s[100], w[100];
    for (int i = 0; i < 100; i++)
        s[i] = w[i] = i;
    st = (QStats){0, 0};
    quick_sort(s, 100, PIVOT_LAST, &st);
    CHECK(same(s, w, 100));
    CHECK_INT(st.compares, 4950);
    CHECK_INT(st.max_depth, 100);
    for (int i = 0; i < 100; i++)
        s[i] = 99 - i;
    st = (QStats){0, 0};
    quick_sort(s, 100, PIVOT_LAST, &st);
    CHECK(same(s, w, 100));
    CHECK_INT(st.compares, 4950);
    CHECK_INT(st.max_depth, 100);

    /* no keys and one key */
    st = (QStats){0, 0};
    quick_sort(s, 0, PIVOT_RANDOM, &st);
    quick_sort(s, 1, PIVOT_LAST, &st);
    quick_sort3(s, 0, &st);
    quick_sort3(s, 1, &st);
    CHECK_INT(st.compares, 0);
    CHECK_INT(st.max_depth, 1);

    /* 1000 random keys (seed 40): both sorts agree with qsort */
    int k[1000], b[1000], c[1000];
    rng_seed(40);
    for (int i = 0; i < 1000; i++)
        k[i] = (int)rng_below(1000000);
    memcpy(b, k, sizeof k);
    memcpy(c, k, sizeof k);
    qsort(c, 1000, sizeof c[0], cmp_int);
    st = (QStats){0, 0};
    quick_sort(b, 1000, PIVOT_RANDOM, &st);
    CHECK(same(b, c, 1000));
    CHECK_INT(st.compares, 10352);
    CHECK_INT(st.max_depth, 19);
    memcpy(b, k, sizeof k);
    st = (QStats){0, 0};
    quick_sort3(b, 1000, &st);
    CHECK(same(b, c, 1000));
    CHECK_INT(st.compares, 16395);
    CHECK_INT(st.max_depth, 7);

    /* 1000 keys from 0 to 9 (seed 41): three-way partitioning */
    rng_seed(41);
    for (int i = 0; i < 1000; i++)
        k[i] = (int)rng_below(10);
    memcpy(b, k, sizeof k);
    memcpy(c, k, sizeof k);
    qsort(c, 1000, sizeof c[0], cmp_int);
    st = (QStats){0, 0};
    quick_sort3(b, 1000, &st);
    CHECK(same(b, c, 1000));
    CHECK_INT(st.compares, 5294);
    CHECK_INT(st.max_depth, 3);
    memcpy(b, k, sizeof k);
    st = (QStats){0, 0};
    quick_sort(b, 1000, PIVOT_RANDOM, &st);
    CHECK(same(b, c, 1000));
    CHECK_INT(st.compares, 53253);

    /* 500 short arrays of small keys (seed 42), against qsort */
    rng_seed(42);
    int bad = 0;
    long long total = 0;
    for (int t = 0; t < 500; t++) {
        size_t n = rng_below(31);
        int m = 1 + (int)rng_below(6);
        for (size_t i = 0; i < n; i++)
            k[i] = (int)rng_below((uint64_t)m);
        memcpy(c, k, n * sizeof k[0]);
        qsort(c, n, sizeof c[0], cmp_int);
        memcpy(b, k, n * sizeof k[0]);
        st = (QStats){0, 0};
        quick_sort(b, n, t % 2 ? PIVOT_RANDOM : PIVOT_LAST, &st);
        bad += !same(b, c, n);
        total += st.compares;
        memcpy(b, k, n * sizeof k[0]);
        st = (QStats){0, 0};
        quick_sort3(b, n, &st);
        bad += !same(b, c, n);
        total += st.compares;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 66311);
    return report("test_quick");
}
