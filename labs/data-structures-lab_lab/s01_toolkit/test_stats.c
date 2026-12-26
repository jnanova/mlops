/* test_stats.c: tests of stats.c (Session 1). The arrays are on the heap, so that the sanitizers and valgrind can
 * see every read past their ends. */
#include <stdlib.h>
#include <string.h>
#include "labtest.h"
#include "stats.h"

static int *heap_copy(const int *a, size_t n) {
    int *b = malloc(n * sizeof *b);
    memcpy(b, a, n * sizeof *b);
    return b;
}

int main(void) {
    const int v[] = {7, -3, 12, 5, 12, 0, -8};
    int *a = heap_copy(v, 7);
    CHECK_INT(sum(a, 7), 25);
    CHECK_INT(sum(a, 0), 0);
    CHECK_INT(max_of(a, 7), 12);
    CHECK_INT(max_of(a, 1), 7);
    CHECK_INT(count_above(a, 7, 5), 3);
    CHECK_INT(count_above(a, 7, 100), 0);
    CHECK_INT(count_above(a, 7, -100), 7);
    CHECK_INT(median_of(a, 7), 5);
    CHECK_INT(median_of(a, 6), 5);               /* 7 -3 12 5 12 0 -> -3 0 5 7 12 12: the lower median is 5 */
    CHECK(memcmp(a, v, sizeof v) == 0);          /* median_of did not change a */
    free(a);

    const int w[] = {-5, -9, -2};
    int *b = heap_copy(w, 3);
    CHECK_INT(max_of(b, 3), -2);                 /* all negative: a maximum that starts at 0 would be wrong */
    CHECK_INT(sum(b, 3), -16);
    free(b);

    int *big = malloc(1000000 * sizeof *big);    /* 10^6 elements of 2000000: the sum needs more than 32 bits */
    for (int i = 0; i < 1000000; i++)
        big[i] = 2000000;
    CHECK(sum(big, 1000000) == 2000000000000LL);
    free(big);
    return report("test_stats");
}
