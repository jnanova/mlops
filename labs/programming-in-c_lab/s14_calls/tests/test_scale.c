#include "labtest.h"
double clamp(double x, double lo, double hi);
double scale(double x, double lo, double hi);

int main(void)
{
    if (STEP("14.5", "clamp")) {
        CHECK_REAL(clamp(5, 0, 10), 5);
        CHECK_REAL(clamp(-3, 0, 10), 0);
        CHECK_REAL(clamp(12, 0, 10), 10);
        CHECK_REAL(clamp(-6, -5, -1), -5);
    }
    if (STEP("14.6", "scale")) {
        CHECK_REAL(scale(127.5, 0, 255), 0.5);
        CHECK_REAL(scale(20, 10, 50), 0.25);
        CHECK_REAL(scale(300, 0, 255), 1);
        CHECK_REAL(scale(-1, 0, 255), 0);
    }
    return RESULT();
}
