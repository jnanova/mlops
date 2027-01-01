/* labtest.h: the small test library of the lab. The files tests/test_NAME.c use it; ./check runs them.
 *
 *   if (STEP("13.1", "larger")) { ... }   the checks of one step; left out while its TODO stands in the program
 *   CHECK_INT(larger(3, 5), 5);           two whole numbers must be equal
 *   CHECK_REAL(mean(a, 3), 2.5);          two real numbers must agree to about 9 digits
 *   CHECK_STR(name, "Asha");              two strings must be equal
 *   CHECK(p != NULL);                     a condition must be true
 *   return RESULT();                      at the end of main
 */
#ifndef LABTEST_H
#define LABTEST_H
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int lt_checks, lt_failed, lt_all_failed;
static char lt_step[100];

static void lt_close(void)
{
    if (lt_step[0] != '\0' && lt_failed == 0) {
        printf("step %s: %d checks passed\n", lt_step, lt_checks);
    }
    lt_all_failed += lt_failed;
    lt_step[0] = '\0';
    fflush(stdout);
}

static int STEP(const char *id, const char *name)
{
    const char *todo = getenv("LAB_TODO");
    char key[20];
    lt_close();
    lt_checks = lt_failed = 0;
    snprintf(key, sizeof key, " %s ", id);
    if (todo != NULL && strstr(todo, key) != NULL) {
        printf("step %s %s: not written yet\n", id, name);
        lt_all_failed++;
        fflush(stdout);
        return 0;
    }
    snprintf(lt_step, sizeof lt_step, "%s %s", id, name);
    return 1;
}

static int lt_bad(void)          /* counts a failed check; says whether to print it: the first three of a step */
{
    lt_failed++;
    if (lt_failed == 1) {
        printf("step %s: not right yet\n", lt_step);
    }
    return lt_failed <= 3;
}

#define CHECK(cond) do { lt_checks++; if (!(cond) && lt_bad()) \
    printf("    this should be true: %s\n", #cond); fflush(stdout); } while (0)

#define CHECK_INT(got, want) do { long long g_ = (long long)(got), w_ = (long long)(want); lt_checks++; \
    if (g_ != w_ && lt_bad()) printf("    %s is %lld, expected %lld\n", #got, g_, w_); fflush(stdout); } while (0)

#define CHECK_REAL(got, want) do { double g_ = (got), w_ = (want); lt_checks++; \
    if (!(fabs(g_ - w_) <= 1e-9 * (1 + fabs(w_))) && lt_bad()) \
        printf("    %s is %.10g, expected %.10g\n", #got, g_, w_); fflush(stdout); } while (0)

#define CHECK_STR(got, want) do { const char *g_ = (got), *w_ = (want); lt_checks++; \
    if ((g_ == NULL || w_ == NULL ? g_ != w_ : strcmp(g_, w_) != 0) && lt_bad()) \
        printf("    %s is \"%s\", expected \"%s\"\n", #got, g_ ? g_ : "(NULL)", w_ ? w_ : "(NULL)"); \
    fflush(stdout); } while (0)

static int RESULT(void)
{
    lt_close();
    return lt_all_failed != 0;
}
#endif
