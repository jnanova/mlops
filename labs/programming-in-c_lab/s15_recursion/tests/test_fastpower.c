#include "labtest.h"
double power(double x, int n);
extern int multiplications;

int main(void)
{
    if (STEP("15.4", "power")) {
        CHECK_REAL(power(2, 10), 1024);
        CHECK_REAL(power(3, 0), 1);
        CHECK_REAL(power(-2, 5), -32);
        CHECK_REAL(power(1.5, 7), 17.0859375);
        multiplications = 0;
        power(1, 1000000000);
        CHECK(multiplications <= 60);
    }
    return RESULT();
}
