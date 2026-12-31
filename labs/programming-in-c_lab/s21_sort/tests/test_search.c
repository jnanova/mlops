#include "labtest.h"
int linear_search(const int a[], int n, int x);
int binary_search(const int a[], int n, int x);
extern int looks;

int main(void)
{
    int a[] = {8, 3, 5, 3}, s[] = {2, 5, 7, 11, 13};
    if (STEP("21.1", "linear_search")) {
        CHECK_INT(linear_search(a, 4, 8), 0);
        CHECK_INT(linear_search(a, 4, 3), 1);
        CHECK_INT(linear_search(a, 4, 9), -1);
        CHECK_INT(linear_search(a, 0, 8), -1);
    }
    if (STEP("21.2", "binary_search")) {
        for (int i = 0; i < 5; i++) {
            CHECK_INT(binary_search(s, 5, s[i]), i);
        }
        CHECK_INT(binary_search(s, 5, 1), -1);
        CHECK_INT(binary_search(s, 5, 6), -1);
        CHECK_INT(binary_search(s, 5, 14), -1);
        CHECK_INT(binary_search(s, 0, 2), -1);
        looks = 0;
        binary_search(s, 5, 14);
        CHECK(looks >= 1 && looks <= 3);
    }
    return RESULT();
}
