/* smooth.c: a moving average, and a histogram.    ./smooth < ../data/temperatures.txt */
#include <stdio.h>

/* out[i] becomes the mean of a[i] to a[i + k - 1]; there are n - k + 1 such windows. */
void moving_average(const double a[], int n, int k, double out[])
{
    /* TODO 20.6: when the window moves one place, one value comes in and one goes out */
    (void)a; for (int i = 0; i + k <= n; i++) { out[i] = 0; }
}

/* Counts the values in bins of equal width between lo and hi; values outside are left out. */
void histogram(const double a[], int n, double lo, double hi, int bins, int count[])
{
    for (int b = 0; b < bins; b++) {
        count[b] = 0;
    }
    /* TODO 20.7: the number of the bin of a value x is (x - lo) / (hi - lo) * bins, cut to a whole number */
    (void)a; (void)n; (void)lo; (void)hi;
}

int main(void)
{
    enum { MAX = 1000, BINS = 8 };
    double t[MAX], m[MAX];
    int count[BINS];
    int n = 0;

    while (n < MAX && scanf("%lf", &t[n]) == 1) {
        n++;
    }
    moving_average(t, n, 7, m);
    printf("Mean of 7 days:");
    for (int i = 0; i + 7 <= n; i += 7) {
        printf(" %.1f", m[i]);
    }
    printf("\n");
    histogram(t, n, 33, 41, BINS, count);
    for (int b = 0; b < BINS; b++) {
        printf("%d to %d: %2d ", 33 + b, 34 + b, count[b]);
        for (int i = 0; i < count[b]; i++) {
            putchar('#');
        }
        putchar('\n');
    }
    return 0;
}
