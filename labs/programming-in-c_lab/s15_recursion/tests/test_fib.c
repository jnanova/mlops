#include "labtest.h"
long long fib(int n);
long long fib_loop(int n);

int main(void)
{
    if (STEP("15.6", "fib")) {
        CHECK_INT(fib(0), 0);
        CHECK_INT(fib(1), 1);
        CHECK_INT(fib(2), 1);
        CHECK_INT(fib(10), 55);
        CHECK_INT(fib(20), 6765);
    }
    if (STEP("15.7", "fib_loop")) {
        CHECK_INT(fib_loop(0), 0);
        CHECK_INT(fib_loop(1), 1);
        CHECK_INT(fib_loop(10), 55);
        CHECK_INT(fib_loop(90), 2880067194370816120LL);
    }
    return RESULT();
}
