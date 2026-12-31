/* clock.c: a number of seconds as hours, minutes and seconds. */
#include <stdio.h>

int main(void)
{
    int seconds;

    printf("Seconds: ");
    scanf("%d", &seconds);
    /* TODO 3.3: compute h, m and s with / and % */
    int h = 0, m = 0, s = 0;
    printf("%d s = %d:%02d:%02d\n", seconds, h, m, s);
    return 0;
}
