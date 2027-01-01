/* results.c: functions with more than one result. */
#include <math.h>
#include <stdio.h>

/* Stores the smallest and the largest of the n values in *min and *max, for n > 0. */
void min_max(const double a[], int n, double *min, double *max)
{
    /* TODO 28.3: both begin with the first value */
    (void)n; *min = *max = -a[0];
}

/* Solves a x^2 + b x + c = 0 for a != 0. Returns the number of real solutions, 0, 1 or 2, and stores them in *x1
 * and *x2, the smaller one first. If there is one solution, both get it; if there is none, nothing is stored. */
int solve(double a, double b, double c, double *x1, double *x2)
{
    /* TODO 28.4: the return value says how many; the solutions go through the pointers */
    *x1 = *x2 = a + b + c; return -1;
}

int main(void)
{
    enum { MAX = 1000 };
    double t[MAX], lo, hi, x1, x2;
    int n = 0;

    while (n < MAX && scanf("%lf", &t[n]) == 1) {
        n++;
    }
    min_max(t, n, &lo, &hi);
    printf("%d values from %.1f to %.1f\n", n, lo, hi);
    if (solve(1, -5, 6, &x1, &x2) == 2) {
        printf("x^2 - 5x + 6 = 0 for x = %g and x = %g\n", x1, x2);
    }
    return 0;
}
