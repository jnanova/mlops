#include "labtest.h"
void swap(int *a, int *b);
void sort3(int *a, int *b, int *c);

int main(void)
{
    int x = 3, y = 8, z = 5;
    if (STEP("28.1", "swap")) {
        swap(&x, &y);
        CHECK_INT(x, 8);
        CHECK_INT(y, 3);
        swap(&z, &z);
        CHECK_INT(z, 5);
    }
    if (STEP("28.2", "sort3")) {
        int p[6][3] = {{1, 2, 3}, {1, 3, 2}, {2, 1, 3}, {2, 3, 1}, {3, 1, 2}, {3, 2, 1}};
        for (int i = 0; i < 6; i++) {
            sort3(&p[i][0], &p[i][1], &p[i][2]);
            CHECK(p[i][0] == 1 && p[i][1] == 2 && p[i][2] == 3);
        }
    }
    return RESULT();
}
