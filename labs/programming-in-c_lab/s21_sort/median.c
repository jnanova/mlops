/* median.c: the value in the middle.    ./median < ../data/temperatures.txt */
#include <stdio.h>

/* Sorts a[0] to a[n - 1] into rising order. */
void sort(double a[], int n)
{
    /* TODO 21.6: insertion sort for real numbers, without counting */
    (void)a; (void)n;
}

/* The median of n values, n > 0: the middle one in sorted order, or the mean of the two in the middle. Sorts a. */
double median(double a[], int n)
{
    /* TODO 21.7: sort, and treat an odd and an even n */
    return a[0] - n;
}

int main(void)
{
    enum { MAX = 1000 };
    double a[MAX];
    double sum = 0;
    int n = 0;

    while (n < MAX && scanf("%lf", &a[n]) == 1) {
        sum += a[n];
        n++;
    }
    printf("mean %.2f, median %.2f\n", sum / n, median(a, n));
    return 0;
}
