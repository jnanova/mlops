/* test_bst.c: tests of bst.c (Session 13). The random test uses the same seed as test_bst.py and must count the
 * same comparisons. */
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "bst.h"

static int same(const long long *a, const long long *b, size_t n) {
    for (size_t i = 0; i < n; i++)
        if (a[i] != b[i])
            return 0;
    return 1;
}

int main(void) {
    Bst t;
    bst_init(&t);
    long long out[1000];
    CHECK_INT(bst_height(&t), -1);
    long long keys[] = {8, 3, 10, 1, 6, 14, 4, 7, 13};
    for (int i = 0; i < 9; i++)
        CHECK_INT(bst_insert(&t, keys[i]), 1);
    CHECK_INT(bst_insert(&t, 6), 0);                    /* no duplicates */
    CHECK_INT(t.n, 9);
    CHECK_INT(bst_height(&t), 3);
    long long sorted[] = {1, 3, 4, 6, 7, 8, 10, 13, 14};
    CHECK_INT(bst_inorder(&t, out), 9);
    CHECK(same(out, sorted, 9));
    Bst e;
    bst_init(&e);
    CHECK_INT(bst_inorder(&e, out), 0);                 /* an empty tree */
    CHECK_INT(bst_contains(&t, 7), 1);
    CHECK_INT(bst_contains(&t, 5), 0);
    long long r1[] = {4, 6, 7, 8, 10};
    CHECK_INT(bst_range(&t, 4, 10, out), 5);
    CHECK(same(out, r1, 5));
    CHECK_INT(bst_range(&t, 15, 20, out), 0);
    CHECK_INT(bst_delete(&t, 5), 0);
    CHECK_INT(bst_delete(&t, 13), 1);                   /* a leaf */
    CHECK_INT(bst_delete(&t, 10), 1);                   /* one child: 14 moves up */
    CHECK_INT(bst_delete(&t, 3), 1);                    /* two children: its successor 4 takes its place */
    CHECK(t.root && t.root->left && t.root->left->left && t.root->left->right && t.root->left->key == 4 &&
          t.root->left->left->key == 1 && t.root->left->right->key == 6);
    CHECK_INT(bst_delete(&t, 8), 1);                    /* the root, with two children: 14 takes its place */
    CHECK(t.root && t.root->key == 14 && t.root->right == NULL);
    long long left[] = {1, 4, 6, 7, 14};
    CHECK_INT(bst_inorder(&t, out), 5);
    CHECK(same(out, left, 5));
    bst_free(&t);
    CHECK_INT(heap_now, 0);

    /* 3000 random inserts, deletes and searches of keys 0 .. 199 against an array of flags (seed 20) */
    rng_seed(20);
    int present[200] = {0}, bad = 0;
    long long want[200];
    for (int s = 0; s < 3000; s++) {
        long long k = (long long)rng_below(200);
        int op = (int)rng_below(3), r;
        if (op == 0) {
            r = bst_insert(&t, k);
            bad += r != !present[k];
            present[k] = 1;
        } else if (op == 1) {
            r = bst_delete(&t, k);
            bad += r != present[k];
            present[k] = 0;
        } else {
            bad += bst_contains(&t, k) != present[k];
        }
        if (s % 100 == 99) {                            /* the whole tree, and one range, against the flags */
            size_t m = 0;
            for (int i = 0; i < 200; i++)
                if (present[i])
                    want[m++] = i;
            bad += bst_inorder(&t, out) != m || !same(out, want, m);
            long long lo = (long long)rng_below(200), hi = lo + (long long)rng_below(50);
            m = 0;
            for (long long i = lo; i <= hi && i < 200; i++)
                if (present[i])
                    want[m++] = i;
            bad += bst_range(&t, lo, hi, out) != m || !same(out, want, m);
        }
    }
    CHECK_INT(bad, 0);
    CHECK_INT(t.compares, 21648);                       /* the same as test_bst.py */
    CHECK_INT(t.visits, 473);
    bst_free(&t);

    /* keys inserted in increasing order make a path */
    for (long long k = 0; k < 1000; k++)
        bst_insert(&t, k);
    CHECK_INT(bst_height(&t), 999);
    CHECK_INT(t.compares, 499500);                      /* 0 + 1 + ... + 999 */
    bst_free(&t);
    CHECK_INT(heap_now, 0);
    return report("test_bst");
}
