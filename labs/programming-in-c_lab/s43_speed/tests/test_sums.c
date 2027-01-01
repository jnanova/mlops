#include "labtest.h"
double seconds(void);
double sum_by_rows(const float *a, int n);
double sum_by_columns(const float *a, int n);

int main(void)
{
    const float a[] = {1, 2, 3, 4, 5, 6, 7, 8, 10};
    if (STEP("43.1", "seconds")) {
        volatile double x = 1;
        double t = seconds();
        for (int i = 0; i < 20000000; i++) {
            x = x * 0.999;
        }
        t = seconds() - t;
        CHECK(t > 0.002 && t < 5);
    }
    if (STEP("43.2", "sum_by_rows")) {
        CHECK_REAL(sum_by_rows(a, 3), 46);
    }
    if (STEP("43.3", "sum_by_columns")) {
        CHECK_REAL(sum_by_columns(a, 3), 46);
    }
    return RESULT();
}
