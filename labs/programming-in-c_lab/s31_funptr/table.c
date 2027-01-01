/* table.c: a function as an argument: a table of values, and the area under a graph. */
#include <math.h>
#include <stdio.h>

/* Prints x and f(x) for n + 1 values of x from a to b, all at the same distance. */
void table(double (*f)(double), double a, double b, int n)
{
    /* TODO 31.1: call f as you would call any function; print x with %6.2f and f(x) with %10.4f */
    (void)f; (void)a; (void)b; (void)n;
}

/* The area under the graph of f from a to b: n strips, each as high as f in the middle of the strip. */
double integrate(double (*f)(double), double a, double b, int n)
{
    /* TODO 31.2: add f at the middle of each strip, and multiply the sum by the width of a strip */
    (void)f; (void)a; (void)b; return -n;
}

double bell(double x)
{
    return exp(-x * x / 2) / sqrt(2 * acos(-1));
}

int main(void)
{
    printf("the bell curve\n");
    table(bell, 0, 3, 6);
    printf("the square root\n");
    table(sqrt, 0, 2, 4);
    printf("area under sin from 0 to pi:       %.6f\n", integrate(sin, 0, acos(-1), 1000));
    printf("area under the bell from -1 to 1:  %.6f\n", integrate(bell, -1, 1, 1000));
    return 0;
}
