#include "labtest.h"
int value_or(const int *p, int fallback);
int *find(int a[], int n, int x);

int main(void)
{
    int a[] = {4, 8, 15, 8}, seven = 7;
    if (STEP("27.3", "value_or")) {
        CHECK_INT(value_or(&seven, 1), 7);
        CHECK_INT(value_or(&a[2], 1), 15);
        CHECK_INT(value_or(NULL, 99), 99);
    }
    if (STEP("27.4", "find")) {
        CHECK(find(a, 4, 4) == &a[0]);
        CHECK(find(a, 4, 8) == &a[1]);
        CHECK(find(a, 4, 16) == NULL);
        CHECK(find(a, 0, 4) == NULL);
    }
    return RESULT();
}
