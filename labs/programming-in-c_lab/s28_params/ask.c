/* ask.c: reading a number safely, whatever the user types. */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

/* Reads a whole number from the text s into *value. Returns false, and leaves *value alone, if s is no number.
 * Spaces and the end of the line may follow the number. */
bool parse_int(const char s[], int *value)
{
    /* TODO 28.5: strtol stores in end the address of the first character that it could not use */
    (void)s; *value = -1; return false;
}

/* Asks until the user types a number from lo to hi, and stores it in *value. Returns false at the end of the input. */
bool ask_int(const char question[], int lo, int hi, int *value)
{
    char line[100];

    /* TODO 28.6: ask, read a line, and try parse_int; return as soon as the number is right */
    (void)question; (void)lo; (void)hi; (void)line; *value = 0; return false;
}

int main(void)
{
    int day, month;

    if (ask_int("Month", 1, 12, &month) && ask_int("Day", 1, 31, &day)) {
        printf("\nday %d of month %d\n", day, month);
    } else {
        printf("\nThe input ended too early.\n");
    }
    return 0;
}
