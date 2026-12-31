#include "labtest.h"
double integrate(double (*f)(double), double a, double b, int n);

static double line(double x) { return 3 * x + 1; }
static double sq(double x) { return x * x; }

int main(void)
{
    if (STEP("31.2", "integrate")) {
        CHECK_REAL(integrate(line, 0, 2, 1), 8);
        CHECK_REAL(integrate(line, 0, 2, 10), 8);
        CHECK_REAL(integrate(sq, 0, 2, 2), 2.5);
        CHECK(fabs(integrate(sq, 0, 3, 10000) - 9) < 1e-6);
    }
    return RESULT();
}
