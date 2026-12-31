#include "labtest.h"
int *common(const int a[], int na, const int b[], int nb, int *n);

int main(void)
{
    if (STEP("36.2", "common")) {
        int a[] = {1, 3, 5, 7}, b[] = {2, 3, 7, 8, 9}, n = -1;
        int *c = common(a, 4, b, 5, &n);
        CHECK(c != NULL && n == 2 && c[0] == 3 && c[1] == 7);
        free(c);
        c = common(a, 4, a, 4, &n);
        CHECK(c != NULL && n == 4 && c[3] == 7);
        free(c);
        c = common(a, 0, b, 5, &n);
        CHECK_INT(n, 0);
        free(c);
    }
    return RESULT();
}
