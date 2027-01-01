#include "labtest.h"
void sort(double a[], int n);
double median(double a[], int n);

int main(void)
{
    if (STEP("21.6", "sort")) {
        double a[] = {2.5, -1, 9, 2.5, 0};
        sort(a, 5);
        CHECK_REAL(a[0], -1);
        CHECK_REAL(a[1], 0);
        CHECK_REAL(a[2], 2.5);
        CHECK_REAL(a[3], 2.5);
        CHECK_REAL(a[4], 9);
    }
    if (STEP("21.7", "median")) {
        double a[] = {9, 1, 5}, b[] = {4, 1, 3, 2}, c[] = {6};
        CHECK_REAL(median(a, 3), 5);
        CHECK_REAL(median(b, 4), 2.5);
        CHECK_REAL(median(c, 1), 6);
    }
    return RESULT();
}
