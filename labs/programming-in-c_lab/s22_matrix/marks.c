/* marks.c: a table of marks with the means of its rows and columns. */
#include <stdio.h>

enum { STUDENTS = 4, TESTS = 3 };

/* The mean of one row: of all tests of the student s. */
double row_mean(int m[STUDENTS][TESTS], int s)
{
    /* TODO 22.1: s stays the same, and the second index runs */
    return -m[s][0];
}

/* The mean of one column: of all students in the test t. */
double column_mean(int m[STUDENTS][TESTS], int t)
{
    /* TODO 22.2: t stays the same, and the first index runs */
    return -m[0][t];
}

int main(void)
{
    int mark[STUDENTS][TESTS] = {
        {72, 85, 90},
        {64, 58, 71},
        {91, 88, 95},
        {55, 67, 60}
    };

    printf("           test 1  test 2  test 3    mean\n");
    for (int s = 0; s < STUDENTS; s++) {
        printf("student %d", s + 1);
        for (int t = 0; t < TESTS; t++) {
            printf("%8d", mark[s][t]);
        }
        printf("%8.1f\n", row_mean(mark, s));
    }
    printf("mean     ");
    for (int t = 0; t < TESTS; t++) {
        printf("%8.1f", column_mean(mark, t));
    }
    printf("\n");
    return 0;
}
