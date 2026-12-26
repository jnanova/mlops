/* test_review.c: tests of review.c (Session 12). The random tests use the same seeds as test_review.py, and must
 * give the same totals. */
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "review.h"

static void test_minstack(void) {
    MinStack s;
    ms_init(&s);
    long long x;
    CHECK_INT(ms_min(&s, &x), -1);
    CHECK_INT(ms_pop(&s, &x), -1);
    long long in[] = {5, 3, 7, 3, 1, 8}, mins[] = {5, 3, 3, 3, 1, 1};
    for (int k = 0; k < 6; k++) {
        CHECK_INT(ms_push(&s, in[k]), 0);
        CHECK_INT(ms_min(&s, &x), 0);
        CHECK_INT(x, mins[k]);
    }
    for (int k = 5; k > 0; k--) {                   /* pop back down: the minimum returns to its earlier values */
        CHECK_INT(ms_pop(&s, &x), 0);
        CHECK_INT(x, in[k]);
        CHECK_INT(ms_min(&s, &x), 0);
        CHECK_INT(x, mins[k - 1]);
    }
    ms_free(&s);

    /* 20000 random pushes and pops, the minimum checked against a scan of the values (seed 12) */
    rng_seed(12);
    long long ref[20000], total = 0;
    size_t n = 0;
    int bad = 0;
    for (int t = 0; t < 20000; t++) {
        if (n == 0 || rng_below(3) != 0) {
            x = (long long)rng_below(1000000) - 500000;
            ms_push(&s, x);
            ref[n++] = x;
        } else {
            ms_pop(&s, &x);
            bad += x != ref[--n];
        }
        if (n > 0) {
            long long lo = ref[0];
            for (size_t k = 1; k < n; k++)
                if (ref[k] < lo)
                    lo = ref[k];
            ms_min(&s, &x);
            bad += x != lo;
            total += x;
        }
    }
    CHECK_INT(bad, 0);
    CHECK_INT(s.n, n);
    CHECK_INT(total, -9965658510LL);                /* the same as test_review.py */
    ms_free(&s);
}

/* the pair of two_sum found by trying every pair, j first */
static int slow_pair(const long long *a, size_t n, long long target, size_t *i, size_t *j) {
    for (size_t q = 1; q < n; q++)
        for (size_t p = 0; p < q; p++)
            if (a[p] + a[q] == target) {
                *i = p;
                *j = q;
                return 1;
            }
    return 0;
}

static void test_two_sum(void) {
    size_t i = 99, j = 99;
    long long a1[] = {2, 7, 11, 15}, a2[] = {3, 2, 4}, a3[] = {3, 3}, a4[] = {-3, 4, 3, 90}, a5[] = {1, 5, 1, 5};
    CHECK_INT(two_sum(a1, 4, 9, &i, &j), 1);
    CHECK(i == 0 && j == 1);
    CHECK_INT(two_sum(a2, 3, 6, &i, &j), 1);
    CHECK(i == 1 && j == 2);                        /* not 0 and 0: a value cannot pair with itself */
    CHECK_INT(two_sum(a3, 2, 6, &i, &j), 1);
    CHECK(i == 0 && j == 1);
    CHECK_INT(two_sum(a4, 4, 0, &i, &j), 1);
    CHECK(i == 0 && j == 2);
    CHECK_INT(two_sum(a5, 4, 6, &i, &j), 1);
    CHECK(i == 0 && j == 1);
    CHECK_INT(two_sum(a5, 4, 2, &i, &j), 1);
    CHECK(i == 0 && j == 2);
    CHECK_INT(two_sum(a1, 4, 100, &i, &j), 0);
    CHECK_INT(two_sum(a1, 0, 9, &i, &j), 0);
    CHECK_INT(two_sum(a1, 1, 4, &i, &j), 0);

    /* 300 random arrays of 1 to 40 values in -25 .. 24, against trying every pair (seed 13) */
    rng_seed(13);
    long long a[40];
    int bad = 0, found = 0;
    for (int t = 0; t < 300; t++) {
        size_t n = 1 + rng_below(40);
        for (size_t k = 0; k < n; k++)
            a[k] = (long long)rng_below(50) - 25;
        long long target = (long long)rng_below(60) - 30;
        size_t i2 = 0, j2 = 0;
        int r1 = two_sum(a, n, target, &i, &j), r2 = slow_pair(a, n, target, &i2, &j2);
        bad += r1 != r2 || (r1 == 1 && (i != i2 || j != j2));
        found += r1 == 1;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(found, 224);                          /* the same as test_review.py */
}

static void test_remove_kth(void) {
    long long a[] = {10, 20, 30, 40, 50}, out[12];
    LNode *h = list_from(a, 5);
    CHECK_INT(remove_kth_from_end(&h, 2), 0);       /* 40 */
    CHECK_INT(list_to(h, out, 8), 4);
    CHECK(out[0] == 10 && out[1] == 20 && out[2] == 30 && out[3] == 50);
    CHECK_INT(remove_kth_from_end(&h, 4), 0);       /* the head, 10 */
    CHECK_INT(list_to(h, out, 8), 3);
    CHECK(out[0] == 20 && out[1] == 30 && out[2] == 50);
    CHECK_INT(remove_kth_from_end(&h, 1), 0);       /* the last, 50 */
    CHECK_INT(remove_kth_from_end(&h, 3), -1);      /* only 2 nodes left */
    CHECK_INT(remove_kth_from_end(&h, 0), -1);
    CHECK_INT(list_to(h, out, 8), 2);
    CHECK(out[0] == 20 && out[1] == 30);
    CHECK_INT(remove_kth_from_end(&h, 2), 0);
    CHECK_INT(remove_kth_from_end(&h, 1), 0);
    CHECK(h == NULL);                               /* the last node removed: the list is empty */
    CHECK_INT(remove_kth_from_end(&h, 1), -1);

    /* 200 random lists of 0 to 11 nodes and k from 0 to n + 1, against removal from an array (seed 14) */
    rng_seed(14);
    int bad = 0, removed = 0;
    for (int t = 0; t < 200; t++) {
        size_t n = rng_below(12);
        long long b[12], want[12];
        for (size_t q = 0; q < n; q++)
            b[q] = 10 * (long long)q;
        size_t k = rng_below(n + 2);
        h = list_from(b, n);
        int r = remove_kth_from_end(&h, k);
        size_t m = 0;
        for (size_t q = 0; q < n; q++)
            if (k == 0 || k > n || q != n - k)
                want[m++] = b[q];
        bad += r != ((k == 0 || k > n) ? -1 : 0);
        bad += list_to(h, out, 12) != m;
        for (size_t q = 0; q < m; q++)
            bad += out[q] != want[q];
        removed += r == 0;
        list_free(h);
    }
    CHECK_INT(bad, 0);
    CHECK_INT(removed, 133);                        /* the same as test_review.py */
}

static void test_queue(void) {
    TSQueue q;
    tq_init(&q);
    long long x;
    CHECK_INT(tq_leave(&q, &x), -1);
    for (long long v = 1; v <= 3; v++)
        tq_join(&q, v);
    CHECK_INT(tq_leave(&q, &x), 0);
    CHECK_INT(x, 1);                                /* first in, first out */
    tq_join(&q, 4);
    for (long long v = 2; v <= 4; v++) {
        CHECK_INT(tq_leave(&q, &x), 0);
        CHECK_INT(x, v);
    }
    CHECK_INT(tq_leave(&q, &x), -1);
    CHECK_INT(q.moves, 4);                          /* 1, 2, 3 moved together, then 4 */
    CHECK_INT(q.max_moves, 3);
    tq_free(&q);

    /* 100000 random joins (60%) and leaves, against an array read from the front (seed 15) */
    static long long ref[100000];
    size_t head = 0, tail = 0;
    long long joins = 0;
    int bad = 0;
    rng_seed(15);
    for (int t = 0; t < 100000; t++) {
        if (tail == head || rng_below(10) < 6) {
            tq_join(&q, t);
            ref[tail++] = t;
            joins++;
        } else {
            bad += tq_leave(&q, &x) != 0 || x != ref[head++];
        }
        bad += tq_size(&q) != tail - head;
    }
    CHECK_INT(bad, 0);
    CHECK(q.moves <= joins);                        /* each value is moved at most once */
    CHECK_INT(joins, 60143);                        /* the same as test_review.py */
    CHECK_INT(q.moves, 58680);
    CHECK_INT(q.max_moves, 19864);
    tq_free(&q);
    CHECK_INT(heap_now, 0);                         /* everything allocated has been freed */
}

int main(void) {
    test_minstack();
    test_two_sum();
    test_remove_kth();
    test_queue();
    return report("test_review");
}
