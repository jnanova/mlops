/* test_avl.c: tests of avl.c (Session 13, extension). The random test uses the same seed as test_avl.py and must
 * make the same rotations. */
#include <math.h>
#include <stdio.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "avl.h"

int main(void) {
    Avl t;
    avl_init(&t);
    CHECK_INT(avl_height(&t), -1);
    long long keys[] = {10, 20, 30, 40, 50, 25, 5, 4, 7};        /* the insertions of the animation of Lecture 19 */
    for (int i = 0; i < 9; i++)
        CHECK_INT(avl_insert(&t, keys[i]), 1);
    CHECK_INT(avl_insert(&t, 25), 0);
    CHECK(avl_check(&t));
    CHECK_INT(t.n, 9);
    CHECK_INT(avl_height(&t), 3);
    CHECK_INT(t.root->key, 30);
    CHECK_INT(t.rotations, 7);
    CHECK(avl_contains(&t, 7) && !avl_contains(&t, 8));
    avl_free(&t);

    for (long long k = 1; k <= 1023; k++)                       /* increasing keys: a path for a plain tree */
        avl_insert(&t, k);
    CHECK(avl_check(&t));
    CHECK_INT(avl_height(&t), 9);                               /* 1023 = 2^10 - 1 keys: a perfect tree */
    CHECK_INT(t.rotations, 1013);
    avl_free(&t);

    /* 5000 random keys in 0 .. 9999 (seed 21): balanced, with the height bound, the same keys as a flag array */
    rng_seed(21);
    static int present[10000];
    int bad = 0;
    for (int s = 0; s < 5000; s++) {
        long long k = (long long)rng_below(10000);
        bad += avl_insert(&t, k) != !present[k];
        present[k] = 1;
    }
    for (long long k = 0; k < 10000; k++)
        bad += avl_contains(&t, k) != present[k];
    CHECK_INT(bad, 0);
    CHECK(avl_check(&t));
    CHECK(avl_height(&t) <= 1.4405 * log2((double)t.n + 2) - 0.3277);
    CHECK_INT(t.n, 3959);                                       /* the same as test_avl.py */
    CHECK_INT(t.rotations, 2739);
    avl_free(&t);
    CHECK_INT(heap_now, 0);
    return report("test_avl");
}
