#include <limits.h>
#include "labtest.h"
int compare_int(const void *p, const void *q);
int compare_digit_sum(const void *p, const void *q);

int main(void)
{
    int a = 3, b = 12, c = 21, lo = INT_MIN, hi = INT_MAX;
    if (STEP("31.5", "compare_int")) {
        CHECK(compare_int(&a, &b) < 0);
        CHECK(compare_int(&b, &a) > 0);
        CHECK_INT(compare_int(&b, &b), 0);
        CHECK(compare_int(&lo, &hi) < 0);
        CHECK(compare_int(&hi, &lo) > 0);
    }
    if (STEP("31.6", "compare_digit_sum")) {
        int d = 9;
        CHECK(compare_digit_sum(&d, &a) < 0);
        CHECK(compare_digit_sum(&a, &d) > 0);
        CHECK(compare_digit_sum(&a, &b) < 0);
        CHECK(compare_digit_sum(&c, &b) > 0);
        CHECK_INT(compare_digit_sum(&c, &c), 0);
    }
    return RESULT();
}
