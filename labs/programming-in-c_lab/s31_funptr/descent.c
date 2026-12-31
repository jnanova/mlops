/* descent.c: the smallest value of a function, found by going downhill. */
#include <math.h>
#include <stdio.h>

/* The slope of f at x, computed from two points close to x. */
double slope(double (*f)(double), double x)
{
    /* TODO 31.3: the difference of f(x + h) and f(x - h), divided by the distance 2h, with h = 0.00001 */
    (void)f; return -x;
}

/* Makes steps downhill from x: each step subtracts rate * slope from x. Returns the last x. */
double descend(double (*f)(double), double x, double rate, int steps)
{
    /* TODO 31.4: one line in a loop */
    (void)f; (void)steps; return x + rate;
}

/* The mean squared error of the model y = w * x on four measured points. */
double loss(double w)
{
    static const double x[4] = {1, 2, 3, 4}, y[4] = {2.1, 3.9, 6.2, 7.8};
    double sum = 0;

    for (int i = 0; i < 4; i++) {
        double error = w * x[i] - y[i];
        sum += error * error;
    }
    return sum / 4;
}

int main(void)
{
    for (int steps = 0; steps <= 25; steps += 5) {
        double w = descend(loss, 0, 0.02, steps);
        printf("%2d steps: w = %.4f, loss %.4f\n", steps, w, loss(w));
    }
    return 0;
}
