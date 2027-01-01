/* stats.c: statistics of a stream of numbers in one pass.    ./stats < ../data/temperatures.txt */
#include <math.h>
#include <stdio.h>

int main(void)
{
    double x;
    int n = 0;
    double sum = 0, min = 0, max = 0;
    double mean = 0, m2 = 0;            /* Welford's method: step 11.3 */

    while (scanf("%lf", &x) == 1) {
        /* TODO 11.1: count x and add it to the sum */
        /* TODO 11.2: update the smallest and the largest value; the first value is both */
        /* TODO 11.3: update the mean and the sum of squared differences m2 */
        mean = x; m2 = x;
    }
    if (n == 0) {
        printf("no numbers\n");
        return 1;
    }
    printf("numbers             %8d\n", n);
    printf("mean                %8.3f\n", sum / n);
    printf("smallest            %8.3f\n", min);
    printf("largest             %8.3f\n", max);
    printf("mean (Welford)      %8.3f\n", mean);
    printf("standard deviation  %8.3f\n", sqrt(m2 / n));
    return 0;
}
