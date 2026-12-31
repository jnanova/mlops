#include "labtest.h"
double with_tax(double price, double rate);

int main(void)
{
    if (STEP("14.1", "with_tax")) {
        CHECK_REAL(with_tax(100, 0.18), 118);
        CHECK_REAL(with_tax(250, 0.05), 262.5);
        CHECK_REAL(with_tax(80, 0), 80);
    }
    return RESULT();
}
