/* test_bsearch.c: tests of bsearch.c (Session 3). Every answer is compared with linear_lower, which is too simple
 * to be wrong, on all boundary cases and on many random sorted arrays with repeated elements. */
#include <stdlib.h>
#include "labtest.h"
#include "rng.h"
#include "bsearch.h"

static int cmp(const void *x, const void *y) { int a = *(const int *)x, b = *(const int *)y; return (a > b) - (a < b); }

int main(void) {
    int a[] = {2, 3, 3, 3, 7, 9};
    CHECK_INT(lower_bound(a, 6, 3), 1);
    CHECK_INT(upper_bound(a, 6, 3), 4);
    CHECK_INT(count_equal(a, 6, 3), 3);
    CHECK_INT(lower_bound(a, 6, 1), 0);    /* smaller than everything */
    CHECK_INT(lower_bound(a, 6, 10), 6);   /* larger than everything: n */
    CHECK_INT(lower_bound(a, 6, 8), 5);    /* between 7 and 9 */
    CHECK(contains(a, 6, 9));
    CHECK(!contains(a, 6, 8));
    CHECK(!contains(a, 6, 10));            /* must not read a[6] */
    CHECK_INT(lower_bound(a, 0, 5), 0);    /* empty array */
    CHECK_INT(count_equal(a, 0, 5), 0);

    int bad = 0;
    rng_seed(3);
    for (int trial = 0; trial < 2000; trial++) {
        size_t n = rng_below(40);
        int *b = malloc((n + 1) * sizeof *b);
        for (size_t i = 0; i < n; i++)
            b[i] = (int)rng_below(20);
        qsort(b, n, sizeof *b, cmp);
        for (int x = -1; x <= 21; x++) {
            size_t want = linear_lower(b, n, x);
            if (lower_bound(b, n, x) != want) bad++;
            if (upper_bound(b, n, x) != linear_lower(b, n, x + 1)) bad++;
            if (contains(b, n, x) != (want < n && b[want] == x)) bad++;
        }
        free(b);
    }
    CHECK_INT(bad, 0);                     /* 2000 random arrays x 23 values x 3 functions agree */

    int *big = malloc(1000000 * sizeof *big);
    for (int i = 0; i < 1000000; i++)
        big[i] = 2 * i;
    bs_probes = 0;
    CHECK_INT(lower_bound(big, 1000000, 777777), 388889);
    CHECK(bs_probes <= 20);                /* ceil(log2(10^6 + 1)) = 20 */
    free(big);
    return report("test_bsearch");
}
