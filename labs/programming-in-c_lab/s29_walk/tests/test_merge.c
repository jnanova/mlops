#include "labtest.h"
void merge(const int a[], int na, const int b[], int nb, int out[]);
void merge_sort(int a[], int n, int tmp[]);

int main(void)
{
    if (STEP("29.6", "merge")) {
        int a[] = {1, 4, 6}, b[] = {2, 4, 5, 9}, out[7], want[] = {1, 2, 4, 4, 5, 6, 9};
        merge(a, 3, b, 4, out);
        for (int i = 0; i < 7; i++) {
            CHECK_INT(out[i], want[i]);
        }
        merge(a, 0, b, 4, out);
        CHECK_INT(out[3], 9);
        merge(a, 3, b, 0, out);
        CHECK_INT(out[2], 6);
    }
    if (STEP("29.7", "merge_sort")) {
        int a[1000], tmp[1000];
        unsigned int s = 1;
        for (int i = 0; i < 1000; i++) {
            s = s * 1664525u + 1013904223u;
            a[i] = (s >> 16) % 500;
        }
        merge_sort(a, 1000, tmp);
        int good = 1;
        for (int i = 0; i + 1 < 1000; i++) {
            good = good && a[i] <= a[i + 1];
        }
        CHECK(good);
        int one[] = {5};
        merge_sort(one, 1, tmp);
        CHECK_INT(one[0], 5);
    }
    return RESULT();
}
