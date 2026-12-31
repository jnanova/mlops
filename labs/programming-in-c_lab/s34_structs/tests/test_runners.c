#include "labtest.h"
typedef struct { char name[32]; double km, minutes; } Runner;
double mean_pace(const Runner r[], int n, double km);
int compare_runner(const void *p, const void *q);

int main(void)
{
    Runner r[4] = {{"A", 5, 30}, {"B", 10, 50}, {"C", 5, 20}, {"D", 5, 30}};
    if (STEP("34.6", "mean_pace")) {
        CHECK_REAL(mean_pace(r, 2, 5), 6);
        CHECK_REAL(mean_pace(r, 3, 5), 5);
        CHECK_REAL(mean_pace(r, 4, 42), 0);
    }
    if (STEP("34.7", "compare_runner")) {
        CHECK(compare_runner(&r[0], &r[1]) < 0);
        CHECK(compare_runner(&r[1], &r[0]) > 0);
        CHECK(compare_runner(&r[0], &r[2]) > 0);
        CHECK(compare_runner(&r[2], &r[0]) < 0);
        CHECK_INT(compare_runner(&r[0], &r[3]), 0);
    }
    return RESULT();
}
