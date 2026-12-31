/* stats.c: the functions of the module stats (Session 39). */
#include <math.h>
#include "stats.h"

double mean(const double a[], int n)
{
    double s = 0;
    for (int i = 0; i < n; i++) {
        s += a[i];
    }
    return s / n;
}

double deviation(const double a[], int n)
{
    double m = mean(a, n), s = 0;
    for (int i = 0; i < n; i++) {
        s += (a[i] - m) * (a[i] - m);
    }
    return sqrt(s / n);
}

int largest(const double a[], int n)
{
    int best = 0;
    for (int i = 1; i < n; i++) {
        if (a[i] > a[best]) {
            best = i;
        }
    }
    return best;
}
