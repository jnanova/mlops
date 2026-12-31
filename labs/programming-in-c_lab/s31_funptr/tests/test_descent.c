#include "labtest.h"
double slope(double (*f)(double), double x);
double descend(double (*f)(double), double x, double rate, int steps);

static double cup(double x) { return (x - 3) * (x - 3) + 1; }

int main(void)
{
    if (STEP("31.3", "slope")) {
        CHECK(fabs(slope(cup, 5) - 4) < 1e-6);
        CHECK(fabs(slope(cup, 3)) < 1e-6);
        CHECK(fabs(slope(sin, 0) - 1) < 1e-6);
    }
    if (STEP("31.4", "descend")) {
        CHECK(fabs(descend(cup, 0, 0.5, 1) - 3) < 1e-4);
        CHECK(fabs(descend(cup, 0, 0.25, 1) - 1.5) < 1e-4);
        CHECK(fabs(descend(cup, 10, 0.1, 100) - 3) < 1e-4);
        CHECK_REAL(descend(cup, 7, 0.1, 0), 7);
    }
    return RESULT();
}
