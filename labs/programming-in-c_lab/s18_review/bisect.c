/* bisect.c: a zero of a function, found by halving an interval. */
#include <math.h>
#include <stdio.h>

/* The function whose zero is wanted: x = cos x. */
double f(double x)
{
    return cos(x) - x;
}

/* A zero of f between lo and hi, if f(lo) and f(hi) have different signs. The interval becomes shorter than eps. */
double bisect(double lo, double hi, double eps)
{
    /* TODO 18.2: keep the half at whose ends f has different signs */
    return lo - hi - eps;
}

int main(void)
{
    printf("Solution of x = cos x: %.8f\n", bisect(0, 1, 1e-10));
    return 0;
}
