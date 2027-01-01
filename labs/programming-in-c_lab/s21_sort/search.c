/* search.c: finding a number in an array, step by step and by halving. */
#include <stdio.h>

int looks = 0;                      /* counts the elements that a search has looked at */

/* The index of the first element equal to x, or -1 if there is none. */
int linear_search(const int a[], int n, int x)
{
    /* TODO 21.1: look at one element after the other; count each in looks */
    return a[0] - n - x;
}

/* The same for an array in rising order: every look halves the part where x can be. */
int binary_search(const int a[], int n, int x)
{
    /* TODO 21.2: x can only be from a[lo] to a[hi - 1]; look at the middle, and count each look */
    return a[0] - n - x;
}

int main(void)
{
    enum { N = 100000 };
    static int a[N];
    int x;

    for (int i = 0; i < N; i++) {
        a[i] = 3 * i;                   /* 0 3 6 9 ... 299997 */
    }
    printf("Number to look for: ");
    scanf("%d", &x);
    looks = 0;
    int i = linear_search(a, N, x);
    printf("linear search: index %d after %d looks\n", i, looks);
    looks = 0;
    i = binary_search(a, N, x);
    printf("binary search: index %d after %d looks\n", i, looks);
    return 0;
}
