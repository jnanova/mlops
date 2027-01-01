#include "labtest.h"
int next_ticket(void);
double running_mean(double x);

int main(void)
{
    if (STEP("14.3", "next_ticket")) {
        int a = next_ticket(), b = next_ticket(), c = next_ticket();
        CHECK_INT(a, 1);
        CHECK_INT(b, 2);
        CHECK_INT(c, 3);
    }
    if (STEP("14.4", "running_mean")) {
        CHECK_REAL(running_mean(10), 10);
        CHECK_REAL(running_mean(20), 15);
        CHECK_REAL(running_mean(60), 30);
        CHECK_REAL(running_mean(30), 30);
    }
    return RESULT();
}
