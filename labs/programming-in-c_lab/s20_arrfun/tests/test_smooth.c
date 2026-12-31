#include "labtest.h"
void moving_average(const double a[], int n, int k, double out[]);
void histogram(const double a[], int n, double lo, double hi, int bins, int count[]);

int main(void)
{
    if (STEP("20.6", "moving_average")) {
        double a[] = {1, 2, 6, 4, 5}, out[5] = {0};
        moving_average(a, 5, 3, out);
        CHECK_REAL(out[0], 3);
        CHECK_REAL(out[1], 4);
        CHECK_REAL(out[2], 5);
        moving_average(a, 5, 1, out);
        CHECK_REAL(out[0], 1);
        CHECK_REAL(out[4], 5);
        moving_average(a, 5, 5, out);
        CHECK_REAL(out[0], 3.6);
    }
    if (STEP("20.7", "histogram")) {
        double a[] = {0, 0.4, 0.5, 0.9, 1.0, 1.7, 2.0, -0.1, 0.45};
        int c[4];
        histogram(a, 9, 0, 2, 4, c);
        CHECK_INT(c[0], 3);
        CHECK_INT(c[1], 2);
        CHECK_INT(c[2], 1);
        CHECK_INT(c[3], 1);
    }
    return RESULT();
}
