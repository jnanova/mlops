#include "labtest.h"
double power(double x, int n);

int main(void)
{
    if (STEP("13.3", "power")) {
        CHECK_REAL(power(2, 10), 1024);
        CHECK_REAL(power(5, 1), 5);
        CHECK_REAL(power(7, 0), 1);
        CHECK_REAL(power(-3, 3), -27);
        CHECK_REAL(power(2, -3), 0.125);
        CHECK_REAL(power(1.5, 4), 5.0625);
    }
    return RESULT();
}
