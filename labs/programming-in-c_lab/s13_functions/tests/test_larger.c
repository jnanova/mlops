#include "labtest.h"
int larger(int a, int b);
int largest3(int a, int b, int c);

int main(void)
{
    if (STEP("13.1", "larger")) {
        CHECK_INT(larger(3, 5), 5);
        CHECK_INT(larger(5, 3), 5);
        CHECK_INT(larger(4, 4), 4);
        CHECK_INT(larger(-7, -2), -2);
    }
    if (STEP("13.2", "largest3")) {
        CHECK_INT(largest3(1, 2, 3), 3);
        CHECK_INT(largest3(3, 1, 2), 3);
        CHECK_INT(largest3(1, 3, 2), 3);
        CHECK_INT(largest3(-5, -3, -4), -3);
    }
    return RESULT();
}
