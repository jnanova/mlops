/* test_isort.c: tests of isort.c (Session 2). */
#include <stdlib.h>
#include "labtest.h"
#include "isort.h"

static int is_sorted(const int *a, size_t n) {
    for (size_t i = 1; i < n; i++)
        if (a[i - 1] > a[i])
            return 0;
    return 1;
}

int main(void) {
    int small[] = {5, 2, 4, 6, 1, 3};
    Counts c = {0, 0};
    isort(small, 6, &c);
    CHECK(is_sorted(small, 6));
    CHECK_INT(small[0], 1);
    CHECK_INT(small[5], 6);
    CHECK_INT(c.comparisons, 12);          /* the trace of Lecture 1: 9 inversions, n - 1 = 5 insertions, ... */
    isort(small, 0, NULL);                 /* n = 0 and c = NULL must both be fine */

    size_t n = 1000;
    int *a = malloc(n * sizeof *a);
    make_input(a, n, 's', 0);
    CHECK_INT(a[0], 0);
    CHECK_INT(a[999], 999);
    c = (Counts){0, 0};
    isort(a, n, &c);
    CHECK_INT(c.comparisons, 999);         /* sorted: one comparison per insertion */
    CHECK_INT(c.moves, 999);

    make_input(a, n, 'r', 0);
    CHECK_INT(a[0], 999);
    c = (Counts){0, 0};
    isort(a, n, &c);
    CHECK(is_sorted(a, n));
    CHECK_INT(c.comparisons, 499500);      /* reversed: n(n-1)/2 */
    CHECK_INT(c.moves, 499500 + 999);

    make_input(a, n, 'x', 7);
    CHECK_INT(a[0], 374487);               /* the same numbers as rng.py with seed 7 */
    c = (Counts){0, 0};
    isort(a, n, &c);
    CHECK(is_sorted(a, n));
    CHECK_INT(c.comparisons, 260096);      /* the same count as isort.py on the same input */
    free(a);
    return report("test_isort");
}
