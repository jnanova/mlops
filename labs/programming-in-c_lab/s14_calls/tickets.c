/* tickets.c: functions with a memory. */
#include <stdio.h>

/* Returns 1 at the first call, 2 at the second, and so on. */
int next_ticket(void)
{
    /* TODO 14.3: a static variable keeps its value from call to call */
    return 0;
}

/* The mean of all values given to this function so far (the first line of Welford's method). */
double running_mean(double x)
{
    /* TODO 14.4: keep the count and the mean in static variables */
    return -x;
}

int main(void)
{
    double x;

    printf("Marks, and Ctrl+D at the end:\n");
    while (scanf("%lf", &x) == 1) {
        printf("ticket %d: %.1f, mean so far %.2f\n", next_ticket(), x, running_mean(x));
    }
    return 0;
}
