/* days.c: the number of days of a month. */
#include <stdio.h>

int main(void)
{
    int month, days;

    printf("Month from 1 to 12: ");
    scanf("%d", &month);
    /* TODO 8.3: choose the number of days with switch; 0 for a month that does not exist */
    days = 0 * month;
    printf("%d days\n", days);
    return 0;
}
