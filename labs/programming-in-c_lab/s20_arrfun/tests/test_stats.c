#include "labtest.h"
double mean(const double a[], int n);
int index_of_max(const double a[], int n);
void centre(double a[], int n);

int main(void)
{
    double a[] = {3, 9, -4, 9, 1}, neg[] = {-5, -2, -9}, one[] = {7};
    if (STEP("20.1", "mean")) {
        CHECK_REAL(mean(a, 5), 3.6);
        CHECK_REAL(mean(a, 2), 6);
        CHECK_REAL(mean(one, 1), 7);
    }
    if (STEP("20.2", "index_of_max")) {
        CHECK_INT(index_of_max(a, 5), 1);
        CHECK_INT(index_of_max(neg, 3), 1);
        CHECK_INT(index_of_max(one, 1), 0);
    }
    if (STEP("20.3", "centre")) {
        double b[] = {1, 2, 6};
        centre(b, 3);
        CHECK_REAL(b[0], -2);
        CHECK_REAL(b[1], -1);
        CHECK_REAL(b[2], 3);
    }
    return RESULT();
}
