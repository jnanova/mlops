#include <stdbool.h>
#include "labtest.h"
bool is_sorted(const int a[], int n);
void selection_sort(int a[], int n);
void insertion_sort(int a[], int n);

static void check_sort(void (*sort)(int a[], int n))
{
    int a[] = {5, 2, 9, 2, -1, 7}, two[] = {2, 1}, one[] = {4};
    int want[] = {-1, 2, 2, 5, 7, 9};
    sort(a, 6);
    for (int i = 0; i < 6; i++) {
        CHECK_INT(a[i], want[i]);
    }
    sort(two, 2);
    CHECK_INT(two[0], 1);
    CHECK_INT(two[1], 2);
    sort(one, 1);
    CHECK_INT(one[0], 4);
    sort(one, 0);
    CHECK_INT(one[0], 4);
}

int main(void)
{
    if (STEP("21.3", "is_sorted")) {
        int a[] = {1, 2, 2, 5}, b[] = {1, 3, 2}, c[] = {2, 1};
        CHECK(is_sorted(a, 4));
        CHECK(!is_sorted(b, 3));
        CHECK(!is_sorted(c, 2));
        CHECK(is_sorted(c, 1));
        CHECK(is_sorted(c, 0));
    }
    if (STEP("21.4", "selection_sort")) {
        check_sort(selection_sort);
    }
    if (STEP("21.5", "insertion_sort")) {
        check_sort(insertion_sort);
    }
    return RESULT();
}
