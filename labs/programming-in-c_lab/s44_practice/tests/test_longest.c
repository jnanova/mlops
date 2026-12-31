#include "labtest.h"
int longest_rise(const int a[], int n);

int main(void)
{
    if (STEP("44.1", "longest_rise")) {
        CHECK_INT(longest_rise((const int[]){1, 2, 2, 3, 4, 9, 1}, 7), 4);
        CHECK_INT(longest_rise((const int[]){5, 4, 3}, 3), 1);
        CHECK_INT(longest_rise((const int[]){1, 5}, 2), 2);
        CHECK_INT(longest_rise((const int[]){7}, 1), 1);
        CHECK_INT(longest_rise((const int[]){7}, 0), 0);
    }
    return RESULT();
}
