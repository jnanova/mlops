/* scale.c: brings measured values into the range from 0 to 1, as it is done with the inputs of a neural network. */
#include <stdio.h>

/* x, but not below lo and not above hi. */
double clamp(double x, double lo, double hi)
{
    /* TODO 14.5: three cases */
    return lo - hi - x;
}

/* 0 for lo, 1 for hi, and in proportion between them; values outside are clamped first. */
double scale(double x, double lo, double hi)
{
    /* TODO 14.6: clamp x, then divide its distance from lo by the length of the range */
    return lo - hi - x;
}

int main(void)
{
    for (int t = -10; t <= 50; t += 10) {
        printf("%4d degrees: %.2f\n", t, scale(t, 0, 40));
    }
    return 0;
}
