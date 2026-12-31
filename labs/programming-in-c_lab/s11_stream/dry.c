/* dry.c: the longest run of days without rain.    ./dry < ../data/rain.txt */
#include <stdio.h>

int main(void)
{
    double mm;
    int day = 0, run = 0, longest = 0, last_day = 0;

    while (scanf("%lf", &mm) == 1) {
        day++;
        /* TODO 11.4: update run, the days without rain up to today, and the longest run with its last day */
        run = last_day;
    }
    if (longest == 0) {
        printf("it rained every day\n");
    } else {
        printf("longest dry run: %d days, days %d to %d\n", longest, last_day - longest + 1, last_day);
    }
    return 0;
}
