#include "labtest.h"
enum { STUDENTS = 4, TESTS = 3 };
double row_mean(int m[STUDENTS][TESTS], int s);
double column_mean(int m[STUDENTS][TESTS], int t);

int main(void)
{
    int m[STUDENTS][TESTS] = {{1, 2, 4}, {3, 3, 3}, {0, 0, 1}, {6, 5, 4}};
    if (STEP("22.1", "row_mean")) {
        CHECK_REAL(row_mean(m, 0), 7.0 / 3);
        CHECK_REAL(row_mean(m, 3), 5);
    }
    if (STEP("22.2", "column_mean")) {
        CHECK_REAL(column_mean(m, 0), 2.5);
        CHECK_REAL(column_mean(m, 2), 3);
    }
    return RESULT();
}
