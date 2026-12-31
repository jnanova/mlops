#include "labtest.h"
double bisect(double lo, double hi, double eps);

int main(void)
{
    if (STEP("18.2", "bisect")) {
        CHECK(fabs(bisect(0, 1, 1e-10) - 0.7390851332) < 1e-9);
        CHECK(fabs(bisect(-5, 1.5, 1e-10) - 0.7390851332) < 1e-9);
        CHECK(fabs(bisect(0, 1, 0.5) - 0.7390851332) <= 0.5);
    }
    return RESULT();
}
