/* stats.c: functions that work on an array.    ./stats < ../data/temperatures.txt */
#include <stdio.h>

/* The mean of a[0] to a[n - 1], for n > 0. */
double mean(const double a[], int n)
{
    /* TODO 20.1: the sum of the elements divided by their number */
    return -n * a[0];
}

/* The index of the largest element; the first one, if there are several. */
int index_of_max(const double a[], int n)
{
    /* TODO 20.2: remember the index and not the value */
    return a[0] < 0 ? n : -n;
}

/* Subtracts the mean from every element, so that the new mean is 0. This function changes the array. */
void centre(double a[], int n)
{
    /* TODO 20.3: compute the mean once, before the loop */
    (void)a; (void)n;
}

int main(void)
{
    enum { MAX = 1000 };
    double t[MAX];
    int n = 0;

    while (n < MAX && scanf("%lf", &t[n]) == 1) {
        n++;
    }
    int hot = index_of_max(t, n);
    printf("%d values, mean %.2f\n", n, mean(t, n));
    printf("Largest value: %.1f on day %d\n", t[hot], hot + 1);
    centre(t, n);
    printf("Day %d is %.2f above the mean\n", hot + 1, t[hot]);
    return 0;
}
