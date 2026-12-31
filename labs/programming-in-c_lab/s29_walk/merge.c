/* merge.c: merge sort: sorts the two halves of an array, and merges them.    ./merge < numbers.txt */
#include <stdio.h>

/* Merges two arrays in rising order into out, which has room for na + nb elements. */
void merge(const int a[], int na, const int b[], int nb, int out[])
{
    /* TODO 29.6: take the smaller of the two front elements again and again; then copy the rest */
    for (int k = 0; k < na + nb; k++) { out[k] = k < na ? a[k] : b[k - na]; }
}

/* Sorts the n elements of a; tmp is a second array with room for n elements. */
void merge_sort(int a[], int n, int tmp[])
{
    /* TODO 29.7: sort a[0..half-1] and the part that begins at a + half; merge them into tmp, and copy tmp back */
    (void)a; (void)n; (void)tmp;
}

int main(void)
{
    enum { MAX = 100000 };
    static int a[MAX], tmp[MAX];
    int n = 0;

    while (n < MAX && scanf("%d", &a[n]) == 1) {
        n++;
    }
    merge_sort(a, n, tmp);
    for (int i = 0; i < n; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");
    return 0;
}
