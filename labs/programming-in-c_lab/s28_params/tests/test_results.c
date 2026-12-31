#include "labtest.h"
void min_max(const double a[], int n, double *min, double *max);
int solve(double a, double b, double c, double *x1, double *x2);

int main(void)
{
    double a[] = {4, -2, 7, 7, 0}, lo = 0, hi = 0, x1 = 0, x2 = 0;
    if (STEP("28.3", "min_max")) {
        min_max(a, 5, &lo, &hi);
        CHECK_REAL(lo, -2);
        CHECK_REAL(hi, 7);
        min_max(a, 1, &lo, &hi);
        CHECK_REAL(lo, 4);
        CHECK_REAL(hi, 4);
    }
    if (STEP("28.4", "solve")) {
        CHECK_INT(solve(1, -5, 6, &x1, &x2), 2);
        CHECK_REAL(x1, 2);
        CHECK_REAL(x2, 3);
        CHECK_INT(solve(-1, 0, 4, &x1, &x2), 2);
        CHECK_REAL(x1, -2);
        CHECK_REAL(x2, 2);
        CHECK_INT(solve(1, -2, 1, &x1, &x2), 1);
        CHECK_REAL(x1, 1);
        CHECK_INT(solve(1, 0, 1, &x1, &x2), 0);
        CHECK_REAL(x1, 1);
    }
    return RESULT();
}
