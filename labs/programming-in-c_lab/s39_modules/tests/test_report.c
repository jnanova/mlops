#include "labtest.h"
#include "stats.h"
#include "stats.h"

int main(void)
{
    double a[] = {2, 4, 4, 4, 5, 5, 7, 9};
    if (STEP("39.2", "mean")) {
        CHECK_REAL(mean(a, 8), 5);
        CHECK_REAL(mean(a, 1), 2);
    }
    if (STEP("39.3", "deviation and largest")) {
        CHECK_REAL(deviation(a, 8), 2);
        CHECK_INT(largest(a, 8), 7);
        CHECK_INT(largest(a + 1, 3), 0);
    }
    return RESULT();
}
