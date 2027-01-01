/* longest.c: the longest part of a list in which every number is larger than the one before. */
#include <stdio.h>

/* The length of the longest rising part of the n values, for n >= 0. */
int longest_rise(const int a[], int n)
{
    /* TODO 44.1: keep the length of the part that ends at a[i], and the largest length so far */
    (void)a; return -n - 1;
}

int main(void)
{
    enum { MAX = 1000 };
    int a[MAX], n = 0;

    while (n < MAX && scanf("%d", &a[n]) == 1) {
        n++;
    }
    printf("longest rise: %d\n", longest_rise(a, n));
    return 0;
}
