#include "labtest.h"
enum { N = 3 };
void transpose(double a[N][N], double t[N][N]);
void multiply_vector(double a[N][N], const double x[N], double y[N]);
void multiply(double a[N][N], double b[N][N], double c[N][N]);

int main(void)
{
    double a[N][N] = {{1, 2, 3}, {4, 5, 6}, {7, 8, 10}}, b[N][N] = {{0, 1, 0}, {0, 0, 1}, {1, 0, 2}}, c[N][N], y[N];
    double x[N] = {1, 0, -1};
    if (STEP("22.3", "transpose")) {
        transpose(a, c);
        CHECK_REAL(c[0][1], 4);
        CHECK_REAL(c[1][0], 2);
        CHECK_REAL(c[2][0], 3);
        CHECK_REAL(c[2][2], 10);
    }
    if (STEP("22.4", "multiply_vector")) {
        multiply_vector(a, x, y);
        CHECK_REAL(y[0], -2);
        CHECK_REAL(y[1], -2);
        CHECK_REAL(y[2], -3);
    }
    if (STEP("22.5", "multiply")) {
        double want[N][N] = {{3, 1, 8}, {6, 4, 17}, {10, 7, 28}};
        multiply(a, b, c);
        for (int i = 0; i < N; i++) {
            for (int j = 0; j < N; j++) {
                CHECK_REAL(c[i][j], want[i][j]);
            }
        }
    }
    return RESULT();
}
