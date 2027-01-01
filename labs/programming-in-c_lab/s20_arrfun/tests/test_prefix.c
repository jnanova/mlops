#include "labtest.h"
void prefix_sums(const double a[], int n, double s[]);
double range_sum(const double s[], int i, int j);

int main(void)
{
    double a[] = {3, 1, 4, 1, 5}, s[6];
    if (STEP("20.4", "prefix_sums")) {
        prefix_sums(a, 5, s);
        CHECK_REAL(s[0], 0);
        CHECK_REAL(s[1], 3);
        CHECK_REAL(s[3], 8);
        CHECK_REAL(s[5], 14);
    }
    if (STEP("20.5", "range_sum")) {
        double p[] = {0, 3, 4, 8, 9, 14};
        CHECK_REAL(range_sum(p, 0, 5), 14);
        CHECK_REAL(range_sum(p, 1, 3), 5);
        CHECK_REAL(range_sum(p, 2, 2), 0);
    }
    return RESULT();
}
