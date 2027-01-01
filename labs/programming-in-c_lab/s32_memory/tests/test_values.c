#include "labtest.h"
double *new_array(int n, double x);

int main(void)
{
    if (STEP("32.3", "new_array")) {
        double *a = new_array(1000, 2.5);
        CHECK(a != NULL);
        if (a != NULL) {
            CHECK_REAL(a[0], 2.5);
            CHECK_REAL(a[999], 2.5);
        }
        free(a);
        CHECK(new_array(0, 1) == NULL);
        CHECK(new_array(-5, 1) == NULL);
    }
    return RESULT();
}
