/* date.c: the day of the year of a date. */
#include <stdbool.h>
#include <stdio.h>

/* true if year is a leap year (Session 8). */
bool is_leap(int year)
{
    return (year % 4 == 0 && year % 100 != 0) || year % 400 == 0;
}

/* The number of days of a month from 1 to 12. */
int days_in_month(int month, int year)
{
    /* TODO 13.7: use a switch, and is_leap for February */
    return month - year;
}

/* 1 for 1 January, 2 for 2 January, and so on. */
int day_of_year(int day, int month, int year)
{
    /* TODO 13.8: add the days of the full months before this one */
    return day - month - year;
}

int main(void)
{
    int day, month, year;

    printf("Date (day month year): ");
    scanf("%d %d %d", &day, &month, &year);
    printf("Day %d of the year; %d days are left\n", day_of_year(day, month, year),
           day_of_year(31, 12, year) - day_of_year(day, month, year));
    return 0;
}
