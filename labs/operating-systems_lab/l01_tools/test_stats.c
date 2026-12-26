/* test_stats.c: the tests of the statistics.
 *     ./test_stats count     step 1.3: counting, sums and the largest
 *     ./test_stats leak      steps 1.5 and 1.6: no memory is left allocated; the test compares the bytes that
 *                            malloc has handed out (mallinfo2, in the GNU C library) before and after */
#include "stats.h"
#include <malloc.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../common/labtest.h"

static int count(void) {
    struct stats s;
    SECTION("1.3 stats_add");
    CHECK_INT(grade_index('a'), 0);
    CHECK_INT(grade_index('e'), 4);
    CHECK_INT(grade_index('\0'), 5);
    stats_init(&s);
    stats_add(&s, 'a', "100.0", "apple juice");
    stats_add(&s, 'a', "300", "dates");
    stats_add(&s, 'a', "", "no energy given");
    stats_add(&s, 'e', "900", "ghee");
    stats_add(&s, '\0', "50", "no grade");
    CHECK_INT(s.n[0], 3);
    CHECK_INT(s.n_energy[0], 2);
    CHECK_NEAR(s.sum_kcal[0], 400.0, 1e-9);
    CHECK_NEAR(s.max_kcal[0], 300.0, 1e-9);
    CHECK_STR(s.max_name[0], "dates");
    CHECK_STR(s.max_name[4], "ghee");
    CHECK_INT(s.n[5], 1);
    CHECK_STR(s.max_name[1], NULL);
    stats_free(&s);
    return report("test_stats count");
}

static int leak(void) {
    struct stats s;
    SECTION("1.5 and 1.6 no leak");
    stats_init(&s);                             /* a first round, so that the C library's own allocations */
    stats_add(&s, 'c', "1", "warm-up");         /* (made once, on first use) are not counted as a leak */
    free(s.max_name[2]);
    size_t before = mallinfo2().uordblks;
    stats_init(&s);
    char name[32];
    for (int i = 0; i < 1000; i++) {            /* rising energy: every product becomes the new largest */
        char kcal[16];
        snprintf(kcal, sizeof kcal, "%d", i);
        snprintf(name, sizeof name, "product number %d", i);
        stats_add(&s, 'c', kcal, name);
    }
    CHECK_STR(s.max_name[2], "product number 999");
    stats_free(&s);
    size_t after = mallinfo2().uordblks;
    if (after != before)
        fprintf(stderr, "  %zu bytes are still allocated after stats_free (run make valgrind to see where)\n",
                after - before);
    CHECK_INT(after, before);
    CHECK_STR(s.max_name[2], NULL);
    return report("test_stats leak");
}

int main(int argc, char **argv) {
    if (argc == 2 && strcmp(argv[1], "count") == 0)
        return count();
    if (argc == 2 && strcmp(argv[1], "leak") == 0)
        return leak();
    fprintf(stderr, "usage: %s count|leak\n", argv[0]);
    return 2;
}
