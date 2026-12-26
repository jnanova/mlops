/* labtest.h: the small test library of the lab (C11, header only).
 *
 *   CHECK(cond)              one check: counts it, and prints the file, line and condition if it fails
 *   CHECK_INT(got, want)     two integers must be equal; prints both if they are not
 *   CHECK_STR(got, want)     two strings must be equal (NULL counts as "(null)")
 *   return report("name");   prints "name: 12 checks passed, 0 failed" and returns 1 if any check failed
 */
#ifndef LABTEST_H
#define LABTEST_H
#include <stdio.h>
#include <string.h>

static int lt_pass = 0, lt_fail = 0;

#define CHECK(cond) do { if (cond) lt_pass++; else { lt_fail++; \
    fprintf(stderr, "%s:%d: CHECK failed: %s\n", __FILE__, __LINE__, #cond); } } while (0)

#define CHECK_INT(got, want) do { long long g_ = (long long)(got), w_ = (long long)(want); \
    if (g_ == w_) lt_pass++; else { lt_fail++; \
    fprintf(stderr, "%s:%d: %s is %lld, expected %lld\n", __FILE__, __LINE__, #got, g_, w_); } } while (0)

#define CHECK_STR(got, want) do { const char *g_ = (got), *w_ = (want); \
    if ((g_ == NULL && w_ == NULL) || (g_ && w_ && strcmp(g_, w_) == 0)) lt_pass++; else { lt_fail++; \
    fprintf(stderr, "%s:%d: %s is \"%s\", expected \"%s\"\n", __FILE__, __LINE__, #got, \
            g_ ? g_ : "(null)", w_ ? w_ : "(null)"); } } while (0)

static int report(const char *name) {
    printf("%s: %d checks passed, %d failed\n", name, lt_pass, lt_fail);
    return lt_fail != 0;
}
#endif
