/* test_review.c: tests of review.c (Session 24). The random tests use the same seeds as test_review.py, and must
 * give the same totals. */
#include <limits.h>
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "review.h"

/* ---- 24A */
/* the nodes of t in order, without recursion; returns how many (at most max) */
static size_t inorder(TNode *t, TNode **out, size_t max) {
    TNode *stack[600];
    size_t sp = 0, n = 0;
    while (sp > 0 || t != NULL) {
        while (t != NULL && sp < 600) {
            stack[sp++] = t;
            t = t->left;
        }
        t = stack[--sp];
        if (n < max)
            out[n++] = t;
        t = t->right;
    }
    return n;
}

static int increasing(TNode **nodes, size_t n) {
    for (size_t k = 1; k < n; k++)
        if (nodes[k - 1]->key >= nodes[k]->key)
            return 0;
    return 1;
}

static void test_is_bst(void) {
    CHECK_INT(is_bst(NULL), 1);
    TNode *t = tn_new(7, NULL, NULL);
    CHECK_INT(is_bst(t), 1);
    tn_free(t);
    t = tn_new(10, tn_new(5, NULL, NULL), tn_new(20, NULL, NULL));
    CHECK_INT(is_bst(t), 1);
    tn_free(t);
    t = tn_new(10, tn_new(20, NULL, NULL), tn_new(5, NULL, NULL));
    CHECK_INT(is_bst(t), 0);
    tn_free(t);
    t = tn_new(10, tn_new(5, NULL, tn_new(12, NULL, NULL)), tn_new(20, NULL, NULL));
    CHECK_INT(is_bst(t), 0);                        /* 12 is the right child of 5, but in the left subtree of 10 */
    tn_free(t);
    t = tn_new(10, tn_new(5, NULL, NULL), tn_new(20, tn_new(8, NULL, NULL), NULL));
    CHECK_INT(is_bst(t), 0);                        /* 8 is in the right subtree of 10 */
    tn_free(t);
    t = tn_new(10, NULL, tn_new(10, NULL, NULL));
    CHECK_INT(is_bst(t), 0);                        /* a repeated key */
    tn_free(t);
    t = tn_new(LLONG_MIN, NULL, tn_new(LLONG_MAX, NULL, NULL));
    CHECK_INT(is_bst(t), 1);                        /* no key is too small or too large to be a bound */
    tn_free(t);

    long long keys[500];
    for (int k = 0; k < 500; k++)
        keys[k] = k;
    TNode *path = bst_of(keys, 500), *nodes[500];   /* keys in increasing order: a path of 500 nodes */
    CHECK_INT(is_bst(path), 1);
    inorder(path, nodes, 500);
    nodes[499]->key = 250;
    CHECK_INT(is_bst(path), 0);
    tn_free(path);

    /* 300 random trees; in about half, one key changed at random (seed 241) */
    rng_seed(241);
    long long valid = 0, nodes_total = 0, k60[60];
    int bad = 0;
    for (int trial = 0; trial < 300; trial++) {
        size_t n = 1 + rng_below(60);
        for (size_t k = 0; k < n; k++)
            k60[k] = (long long)rng_below(1000);
        t = bst_of(k60, n);
        size_t cnt = inorder(t, nodes, 500);
        if (rng_below(2)) {
            size_t i = rng_below(cnt);
            nodes[i]->key = (long long)rng_below(1000);
        }
        int ok = is_bst(t);
        bad += ok != increasing(nodes, cnt);
        valid += ok;
        nodes_total += (long long)cnt;
        tn_free(t);
    }
    CHECK_INT(bad, 0);
    CHECK_INT(valid, 162);                          /* the same as test_review.py */
    CHECK_INT(nodes_total, 9165);
}

/* ---- 24B */
static void test_median(void) {
    RunMedian m;
    rm_init(&m);
    long long x, med = 0;
    CHECK_INT(rm_median(&m, &med), -1);
    long long in[] = {5, 15, 1, 3, 8, 7, 9, 10, 20, 2}, want[] = {5, 5, 5, 3, 5, 5, 7, 7, 8, 7};  /* Exercise
                                                                E3.9 of the theory course, and three more */
    for (int k = 0; k < 10; k++) {
        CHECK_INT(rm_add(&m, in[k]), 0);
        CHECK_INT(rm_median(&m, &med), 0);
        CHECK_INT(med, want[k]);
    }
    rm_free(&m);

    /* 5000 random values with repeats, each median checked against a sorted array (seed 242) */
    static long long ref[5000];
    long long total = 0;
    int bad = 0;
    rng_seed(242);
    for (size_t n = 0; n < 5000; n++) {
        x = (long long)rng_below(1000) - 500;
        bad += rm_add(&m, x) != 0;
        size_t k = n;
        while (k > 0 && ref[k - 1] > x) {           /* insertion into the sorted array */
            ref[k] = ref[k - 1];
            k--;
        }
        ref[k] = x;
        bad += rm_median(&m, &med) != 0 || med != ref[n / 2];   /* n + 1 values: the lower median is ref[n / 2] */
        bad += !(m.lo.n == m.hi.n || m.lo.n == m.hi.n + 1);
        bad += m.hi.n > 0 && ih_top(&m.lo) > ih_top(&m.hi);
        total += med;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 38591);                        /* the same as test_review.py */
    CHECK_INT(m.moves, 2520);
    rm_free(&m);
    for (x = 1; x <= 1000; x++)
        rm_add(&m, x);
    CHECK_INT(rm_median(&m, &med), 0);
    CHECK_INT(med, 500);
    CHECK_INT(m.lo.n, 500);
    CHECK_INT(m.hi.n, 500);
    CHECK_INT(m.moves, 499);
    rm_free(&m);
}

/* ---- 24C */
static int same_intervals(const Interval *a, size_t n, const int *want, size_t k) {
    if (n != k)
        return 0;
    for (size_t i = 0; i < n; i++)
        if (a[i].start != want[2 * i] || a[i].end != want[2 * i + 1])
            return 0;
    return 1;
}

static void test_merge(void) {
    Interval a[32];
    CHECK_INT(merge_intervals(a, 0), 0);
    Interval t1[] = {{1, 3}, {2, 6}, {8, 10}, {15, 18}}, t2[] = {{1, 4}, {4, 5}}, t3[] = {{1, 10}, {2, 3}, {4, 5}},
             t4[] = {{5, 7}, {1, 2}, {2, 3}, {9, 12}, {6, 9}}, t5[] = {{3, 4}, {1, 2}};
    int w1[] = {1, 6, 8, 10, 15, 18}, w2[] = {1, 5}, w3[] = {1, 10}, w4[] = {1, 3, 5, 12}, w5[] = {1, 2, 3, 4};
    CHECK(same_intervals(t1, merge_intervals(t1, 4), w1, 3));      /* two overlap */
    CHECK(same_intervals(t2, merge_intervals(t2, 2), w2, 1));      /* two touch */
    CHECK(same_intervals(t3, merge_intervals(t3, 3), w3, 1));      /* two inside a third */
    CHECK(same_intervals(t4, merge_intervals(t4, 5), w4, 2));      /* not in order */
    CHECK(same_intervals(t5, merge_intervals(t5, 2), w5, 2));      /* a gap of one */

    /* 500 random sets of 1 to 30 intervals, against the unit cells [t, t + 1) they cover (seed 243) */
    rng_seed(243);
    long long pieces = 0, length = 0;
    int bad = 0;
    for (int trial = 0; trial < 500; trial++) {
        size_t n = 1 + rng_below(30);
        unsigned char cover[130] = {0};
        for (size_t i = 0; i < n; i++) {
            a[i].start = (int)rng_below(100);
            a[i].end = a[i].start + 1 + (int)rng_below(20);
            for (int t = a[i].start; t < a[i].end; t++)
                cover[t] = 1;
        }
        size_t k = merge_intervals(a, n), r = 0;
        for (int t = 0; t < 130; t++) {             /* each run of covered cells must be the next interval */
            if (!cover[t] || (t > 0 && cover[t - 1]))
                continue;
            int e = t;
            while (e < 130 && cover[e])
                e++;
            bad += r >= k || a[r].start != t || a[r].end != e;
            r++;
        }
        bad += r != k;
        pieces += (long long)k;
        for (size_t i = 0; i < k && i < r; i++)
            length += a[i].end - a[i].start;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(pieces, 1436);                        /* the same as test_review.py */
    CHECK_INT(length, 38572);
}

/* ---- 24D */
/* the length of a longest strictly increasing subsequence, by trying every subset of positions (n <= 12) */
static long lis_brute(const long long *a, size_t n) {
    long best = 0;
    for (unsigned s = 0; s < (1u << n); s++) {
        long len = 0, ok = 1;
        long long last = LLONG_MIN;
        for (size_t i = 0; i < n && ok; i++)
            if (s >> i & 1) {
                ok = len == 0 || a[i] > last;
                last = a[i];
                len++;
            }
        if (ok && len > best)
            best = len;
    }
    return best;
}

static int lis_is(const long long *a, size_t n, const long long *want, long k) {
    long long out[32];
    if (lis(a, n, out) != k)
        return 0;
    for (long i = 0; i < k; i++)
        if (out[i] != want[i])
            return 0;
    return 1;
}

static void test_lis(void) {
    long long out[32] = {0};
    CHECK_INT(lis(out, 0, out), 0);
    long long a1[] = {7}, a2[] = {3, 10, 2, 1, 20}, w2[] = {3, 10, 20}, a3[] = {5, 4, 3, 2, 1}, w3[] = {5},
              a4[] = {2, 2, 2}, w4[] = {2}, a5[] = {0, 8, 4, 12, 2, 10, 6, 14, 1, 9, 5, 13, 3, 11, 7, 15},
              w5[] = {0, 4, 6, 9, 13, 15}, a6[] = {1, 3, 2, 4}, w6[] = {1, 3, 4}, a7[] = {5, 2, 8, 6, 3, 6, 9, 7},
              w7[] = {2, 3, 6, 9};
    CHECK(lis_is(a1, 1, a1, 1));
    CHECK(lis_is(a2, 5, w2, 3));
    CHECK(lis_is(a3, 5, w3, 1));                    /* decreasing: the first value */
    CHECK(lis_is(a4, 3, w4, 1));                    /* equal values: strictly increasing */
    CHECK(lis_is(a7, 8, w7, 4));                    /* Tutorial 12 of the theory course */
    CHECK(lis_is(a5, 16, w5, 6));                   /* 0 to 15 in bit-reversed order, with the ties of review.h */
    CHECK(lis_is(a6, 4, w6, 3));                    /* the first predecessor among equals */

    /* 200 random arrays of 0 to 10 values below 10, against the search of every subsequence (seed 244) */
    rng_seed(244);
    long long a[10], total = 0;
    int bad = 0;
    for (int trial = 0; trial < 200; trial++) {
        size_t n = rng_below(11);
        for (size_t i = 0; i < n; i++)
            a[i] = (long long)rng_below(10);
        long k = lis(a, n, out);
        bad += k != lis_brute(a, n);
        for (long i = 1; i < k; i++)                /* increasing */
            bad += out[i - 1] >= out[i];
        size_t p = 0;                               /* a subsequence of a */
        for (long i = 0; i < k; i++) {
            while (p < n && a[p] != out[i])
                p++;
            bad += p == n;
            p += p < n;
        }
        total += k;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 495);                          /* the same as test_review.py */
    CHECK_INT(heap_now, 0);
}

int main(void) {
    test_is_bst();
    test_median();
    test_merge();
    test_lis();
    return report("test_review");
}
