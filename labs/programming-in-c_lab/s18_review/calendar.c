/* calendar.c: a month as a calendar page. */
#include <stdio.h>

/* Prints a month with the given number of days. first is the weekday of its first day: 0 for Monday, 6 for Sunday. */
void print_month(int first, int days)
{
    printf(" Mo Tu We Th Fr Sa Su\n");
    /* TODO 18.3: first the empty places; after every Sunday begin a new line */
    (void)first; (void)days;
}

int main(void)
{
    int first, days;

    printf("Weekday of the first day (0 = Monday), and number of days: ");
    scanf("%d %d", &first, &days);
    printf("\n");
    print_month(first, days);
    return 0;
}
