#include "labtest.h"
long long copies_by_step(int n, int step);
long long copies_by_doubling(int n);

int main(void)
{
    if (STEP("33.2", "copies_by_step")) {
        CHECK_INT(copies_by_step(5, 1), 10);
        CHECK_INT(copies_by_step(5, 2), 4);
        CHECK_INT(copies_by_step(1, 1), 0);
        CHECK_INT(copies_by_step(100000, 1), 4999950000);
    }
    if (STEP("33.3", "copies_by_doubling")) {
        CHECK_INT(copies_by_doubling(5), 7);
        CHECK_INT(copies_by_doubling(8), 7);
        CHECK_INT(copies_by_doubling(9), 15);
        CHECK_INT(copies_by_doubling(1), 0);
    }
    return RESULT();
}
