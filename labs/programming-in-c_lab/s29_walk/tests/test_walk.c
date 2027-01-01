#include "labtest.h"
double sum(const double *p, const double *end);
int length(const char *s);
const char *find_char(const char *s, char c);

int main(void)
{
    double a[] = {1, 2, 4, 8};
    const char *t = "level";
    if (STEP("29.1", "sum")) {
        CHECK_REAL(sum(a, a + 4), 15);
        CHECK_REAL(sum(a + 1, a + 3), 6);
        CHECK_REAL(sum(a, a), 0);
    }
    if (STEP("29.2", "length")) {
        CHECK_INT(length(""), 0);
        CHECK_INT(length("two words"), 9);
    }
    if (STEP("29.3", "find_char")) {
        CHECK(find_char(t, 'l') == t);
        CHECK(find_char(t, 'v') == t + 2);
        CHECK(find_char(t, 'x') == NULL);
        CHECK(find_char("", 'x') == NULL);
    }
    return RESULT();
}
