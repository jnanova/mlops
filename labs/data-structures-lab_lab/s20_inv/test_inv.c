/* test_inv.c: tests of inv.c (Session 20). The random tests use the same seeds as test_inv.py and must find the same
 * counts; insertion sort of Session 2 (isort.c) checks them in another way, since it makes one shift for each
 * inversion. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "labtest.h"
#include "rng.h"
#include "isort.h"
#include "inv.h"

static int sorted(const int *a, size_t n) {
    for (size_t i = 1; i < n; i++)
        if (a[i - 1] > a[i])
            return 0;
    return 1;
}

static void shuffle(int *a, size_t n) {                 /* Fisher-Yates, as Rng.shuffle of rng.py */
    for (size_t i = n - 1; i > 0; i--) {
        size_t j = rng_below(i + 1);
        int t = a[i];
        a[i] = a[j];
        a[j] = t;
    }
}

int main(void) {
    /* the example of Lecture 30 */
    int a[] = {3, 7, 1, 8, 2, 6, 5, 4};
    CHECK_INT(inv_brute(a, 8), 14);
    CHECK_INT(count_inversions(a, 8), 14);
    CHECK(sorted(a, 8));

    /* the two halves of the example, sorted, give its 9 split inversions */
    int h[] = {1, 3, 7, 8, 2, 4, 5, 6}, buf[8];
    CHECK_INT(merge_count(h, 0, 4, 8, buf), 9);
    CHECK(sorted(h, 8));

    /* no keys, one key, equal keys, increasing and decreasing keys */
    int b[1000], c[1000];
    CHECK_INT(count_inversions(b, 0), 0);
    b[0] = 4;
    CHECK_INT(count_inversions(b, 1), 0);
    int e[] = {5, 5, 5};
    CHECK_INT(inv_brute(e, 3), 0);
    CHECK_INT(count_inversions(e, 3), 0);
    for (int i = 0; i < 100; i++)
        b[i] = i;
    CHECK_INT(count_inversions(b, 100), 0);
    for (int i = 0; i < 100; i++)
        b[i] = 99 - i;
    CHECK_INT(inv_brute(b, 100), 4950);
    CHECK_INT(count_inversions(b, 100), 4950);

    /* 1000 random keys (seed 70): the two counts agree, and insertion sort shifts the keys once for each inversion
     * (it counts n - 1 more moves, the insertions themselves) */
    rng_seed(70);
    for (int i = 0; i < 1000; i++)
        b[i] = (int)rng_below(1000000);
    memcpy(c, b, sizeof b);
    CHECK_INT(inv_brute(b, 1000), 242347);
    Counts ct = {0, 0};
    isort(c, 1000, &ct);
    CHECK_INT(ct.moves - 999, 242347);
    CHECK_INT(count_inversions(b, 1000), 242347);
    CHECK(sorted(b, 1000));

    /* 1000 keys from 0 to 9 (seed 71): many equal keys */
    rng_seed(71);
    for (int i = 0; i < 1000; i++)
        b[i] = (int)rng_below(10);
    CHECK_INT(inv_brute(b, 1000), 228532);
    CHECK_INT(count_inversions(b, 1000), 228532);

    /* 500 short arrays (seed 72), half of them with small keys */
    rng_seed(72);
    int bad = 0;
    long long total = 0;
    for (int t = 0; t < 500; t++) {
        size_t n = rng_below(41);
        int m = t % 2 ? 1 + (int)rng_below(8) : 1000;
        for (size_t i = 0; i < n; i++)
            b[i] = (int)rng_below((uint64_t)m);
        long long x = inv_brute(b, n), y = count_inversions(b, n);
        bad += x != y || !sorted(b, n);
        total += y;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 59029);

    /* Kendall's tau: the six items of the figure of Lecture 30, the same and opposite orders */
    int r1[] = {0, 1, 2, 3, 4, 5}, r2[] = {1, 0, 3, 5, 2, 4}, r3[] = {5, 4, 3, 2, 1, 0};
    CHECK(fabs(kendall_tau(r1, r2, 6) - (1 - 16.0 / 30)) < 1e-12);
    CHECK(kendall_tau(r1, r1, 6) == 1);
    CHECK(kendall_tau(r1, r3, 6) == -1);

    /* two random orders of 1000 items (seed 74): 242 679 pairs disagree */
    for (int i = 0; i < 1000; i++)
        b[i] = c[i] = i;
    rng_seed(74);
    shuffle(b, 1000);
    shuffle(c, 1000);
    CHECK(fabs(kendall_tau(b, c, 1000) - (1 - 4.0 * 242679 / (1000.0 * 999))) < 1e-12);
    return report("test_inv");
}
