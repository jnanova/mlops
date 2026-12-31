#include "labtest.h"
int sum_digits(int n);

int main(void)
{
    if (STEP("15.2", "sum_digits")) {
        CHECK_INT(sum_digits(0), 0);
        CHECK_INT(sum_digits(7), 7);
        CHECK_INT(sum_digits(2027), 11);
        CHECK_INT(sum_digits(999999999), 81);
    }
    return RESULT();
}
