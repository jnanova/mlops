#include "labtest.h"
void rotate(int a[], int n, int k);

int main(void)
{
    if (STEP("36.1", "rotate")) {
        int a[] = {1, 2, 3, 4, 5};
        rotate(a, 5, 2);
        CHECK(a[0] == 3 && a[1] == 4 && a[2] == 5 && a[3] == 1 && a[4] == 2);
        rotate(a, 5, 0);
        CHECK(a[0] == 3 && a[4] == 2);
        rotate(a, 5, 5);
        CHECK(a[0] == 3 && a[4] == 2);
        rotate(a, 5, 3);
        CHECK(a[0] == 1 && a[4] == 5);
    }
    return RESULT();
}
