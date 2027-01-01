#include <stdbool.h>
#include "labtest.h"
void reverse(int a[], int n);
bool find_pair(const int a[], int n, int total, const int **first, const int **second);

int main(void)
{
    if (STEP("29.4", "reverse")) {
        int a[] = {1, 2, 3, 4, 5}, b[] = {1, 2};
        reverse(a, 5);
        CHECK(a[0] == 5 && a[1] == 4 && a[2] == 3 && a[3] == 2 && a[4] == 1);
        reverse(b, 2);
        CHECK(b[0] == 2 && b[1] == 1);
        reverse(b, 1);
        CHECK_INT(b[0], 2);
    }
    if (STEP("29.5", "find_pair")) {
        int a[] = {1, 3, 4, 7, 11, 18};
        const int *p = NULL, *q = NULL;
        CHECK(find_pair(a, 6, 14, &p, &q));
        CHECK(p == a + 1 && q == a + 4);
        CHECK(find_pair(a, 6, 4, &p, &q));
        CHECK(p == a && q == a + 1);
        CHECK(!find_pair(a, 6, 6, &p, &q));
        CHECK(!find_pair(a, 1, 2, &p, &q));
    }
    return RESULT();
}
