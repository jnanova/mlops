#include "labtest.h"
long long factorial(int n);

int main(void)
{
    if (STEP("15.1", "factorial")) {
        CHECK_INT(factorial(0), 1);
        CHECK_INT(factorial(1), 1);
        CHECK_INT(factorial(5), 120);
        CHECK_INT(factorial(20), 2432902008176640000LL);
    }
    return RESULT();
}
