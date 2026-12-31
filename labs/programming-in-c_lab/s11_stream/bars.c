/* bars.c: a bar chart in the terminal.    ./bars < ../data/temperatures.txt */
#include <stdio.h>

int main(void)
{
    double x;
    int day = 0;

    while (scanf("%lf", &x) == 1) {
        day++;
        printf("%3d %5.1f ", day, x);
        /* TODO 11.7: print one # for every full half degree above 30, then a new line */
        putchar('\n');
    }
    return 0;
}
