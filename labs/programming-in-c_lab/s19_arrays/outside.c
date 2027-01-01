/* outside.c: should print the largest temperature of a week, but there is a mistake in it. */
#include <stdio.h>

int main(void)
{
    double temperature[7] = {34.5, 35.0, 33.8, 36.1, 37.2, 36.6, 35.9};
    double max = temperature[0];

    /* TODO 19.6: run it with the sanitizer, read the report, and repair the line */
    for (int day = 1; day <= 7; day++) {
        if (temperature[day] > max) {
            max = temperature[day];
        }
    }
    printf("Highest temperature: %.1f\n", max);
    return 0;
}
