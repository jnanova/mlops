/* test_msort.c: tests of msort.c (Session 4). */
#include <stdlib.h>
#include "labtest.h"
#include "bench.h"
#include "rng.h"
#include "msort.h"

static int cmp(const void *x, const void *y) { int a = *(const int *)x, b = *(const int *)y; return (a > b) - (a < b); }

int main(void) {
    int a[] = {5, 2, 4, 7, 1, 3, 2, 6};
    MsortStats st = {0, 0};
    CHECK_INT(msort(a, 8, &st), 0);
    int want[] = {1, 2, 2, 3, 4, 5, 6, 7};
    int same = 1;
    for (int i = 0; i < 8; i++) same &= a[i] == want[i];
    CHECK(same);
    CHECK_INT(st.max_depth, 4);            /* 8, 4, 2, 1 elements */
    CHECK(st.comparisons <= 8 * 3 - 8 + 1); /* at most n lg n - n + 1 = 17 */

    int one[] = {42};
    CHECK_INT(msort(one, 1, NULL), 0);
    CHECK_INT(one[0], 42);
    CHECK_INT(msort(NULL, 0, NULL), 0);    /* an empty array */

    int bad = 0;
    rng_seed(4);
    for (int t = 0; t < 300; t++) {
        size_t n = rng_below(300);
        int *b = malloc((n + 1) * sizeof *b), *c = malloc((n + 1) * sizeof *c);
        for (size_t i = 0; i < n; i++)
            b[i] = c[i] = (int)rng_below(50);
        msort(b, n, NULL);
        qsort(c, n, sizeof *c, cmp);
        for (size_t i = 0; i < n; i++)
            bad += b[i] != c[i];
        free(b);
        free(c);
    }
    CHECK_INT(bad, 0);                     /* agrees with qsort on 300 random arrays */

    size_t n = 100000;
    int *big = malloc(n * sizeof *big);
    rng_seed(9);
    for (size_t i = 0; i < n; i++)
        big[i] = (int)rng_below(1000000);
    heap_reset();
    st = (MsortStats){0, 0};
    msort(big, n, &st);
    CHECK_INT(heap_peak, n * sizeof(int) + 1);   /* one buffer of n ints, and nothing more */
    CHECK_INT(heap_now, 0);                      /* the buffer was freed */
    CHECK_INT(st.max_depth, 18);                 /* ceil(lg 100000) + 1 */
    CHECK_INT(st.comparisons, 1536469);          /* the same count as msort.py on the same input */
    free(big);
    return report("test_msort");
}
