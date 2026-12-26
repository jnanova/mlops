/* labtest.h: the small test library of the lab (C11, header only).
 *
 *   CHECK(cond)              one check: counts it, and prints the file, line and condition if it fails
 *   CHECK_INT(got, want)     two integers must be equal; prints both if they are not
 *   CHECK_STR(got, want)     two strings must be equal (NULL counts as "(null)")
 *   CHECK_NEAR(got, want, tol)  two numbers must differ by at most tol
 *   SECTION("2.1 write_all") prints the step being tested, so that a failure names it
 *   return report("name");   prints "name: 12 checks passed, 0 failed" and returns 1 if any check failed
 */
#ifndef LABTEST_H
#define LABTEST_H
#include <math.h>
#include <stdio.h>
#include <string.h>

static int lt_pass = 0, lt_fail = 0;
static const char *lt_section = "";

#define SECTION(name) do { lt_section = (name); } while (0)

#define CHECK(cond) do { if (cond) lt_pass++; else { lt_fail++; \
    fprintf(stderr, "%s:%d: [%s] CHECK failed: %s\n", __FILE__, __LINE__, lt_section, #cond); } } while (0)

#define CHECK_INT(got, want) do { long long g_ = (long long)(got), w_ = (long long)(want); \
    if (g_ == w_) lt_pass++; else { lt_fail++; \
    fprintf(stderr, "%s:%d: [%s] %s is %lld, expected %lld\n", __FILE__, __LINE__, lt_section, #got, g_, w_); } \
    } while (0)

#define CHECK_STR(got, want) do { const char *g_ = (got), *w_ = (want); \
    if ((g_ == NULL && w_ == NULL) || (g_ && w_ && strcmp(g_, w_) == 0)) lt_pass++; else { lt_fail++; \
    fprintf(stderr, "%s:%d: [%s] %s is \"%s\", expected \"%s\"\n", __FILE__, __LINE__, lt_section, #got, \
            g_ ? g_ : "(null)", w_ ? w_ : "(null)"); } } while (0)

#define CHECK_NEAR(got, want, tol) do { double g_ = (got), w_ = (want); \
    if (fabs(g_ - w_) <= (tol)) lt_pass++; else { lt_fail++; \
    fprintf(stderr, "%s:%d: [%s] %s is %.6g, expected %.6g (within %g)\n", __FILE__, __LINE__, lt_section, \
            #got, g_, w_, (double)(tol)); } } while (0)

static int report(const char *name) {
    printf("%s: %d checks passed, %d failed\n", name, lt_pass, lt_fail);
    return lt_fail != 0;
}
#endif
