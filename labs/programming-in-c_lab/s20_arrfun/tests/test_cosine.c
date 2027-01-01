#include "labtest.h"
double dot(const double a[], const double b[], int n);
double cosine(const double a[], const double b[], int n);

int main(void)
{
    double a[] = {1, 2, 3}, b[] = {4, -5, 6}, c[] = {2, 4, 6}, e1[] = {3, 0}, e2[] = {0, 8};
    if (STEP("20.8", "dot")) {
        CHECK_REAL(dot(a, b, 3), 12);
        CHECK_REAL(dot(a, a, 3), 14);
        CHECK_REAL(dot(a, b, 1), 4);
    }
    if (STEP("20.9", "cosine")) {
        CHECK_REAL(cosine(a, c, 3), 1);
        CHECK_REAL(cosine(e1, e2, 2), 0);
        CHECK_REAL(cosine(a, b, 3), 12 / sqrt(14.0 * 77.0));
    }
    return RESULT();
}
