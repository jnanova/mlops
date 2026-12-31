/* weather.c: reads a table of days in CSV form and writes a report.    ./weather ../data/weather.csv report.txt */
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

enum { MAX_DAYS = 366 };

typedef struct {
    int day;
    double tmax, tmin, rain;    /* the highest and the lowest temperature in degrees Celsius, the rain in mm */
} Day;

/* Reads a line such as 12,35.2,24.3,0.0 into *d. Returns false if the line does not have this form. */
bool parse_day(const char line[], Day *d)
{
    /* TODO 37.2: sscanf reads from a string; how many values must it find? */
    (void)line; (void)d; return false;
}

/* Reads the table into d, at most max days, and returns their number. The first line is a heading. A line that cannot
 * be read is reported on standard error with its number, and left out. */
int read_days(FILE *f, Day d[], int max)
{
    /* TODO 37.3: count the lines, and count the days separately */
    (void)f; (void)d; (void)max; return 0;
}

/* Writes the report on n > 0 days to the file f. */
void write_report(FILE *f, const Day d[], int n)
{
    /* TODO 37.4: the hottest day, the mean of the highest temperatures, the sum of the rain; use fprintf */
    (void)f; (void)d; (void)n;
}

FILE *open_or_complain(const char name[], const char mode[])
{
    FILE *f = fopen(name, mode);
    if (f == NULL) {
        fprintf(stderr, "weather: %s: %s\n", name, strerror(errno));
    }
    return f;
}

int main(int argc, char *argv[])
{
    static Day d[MAX_DAYS];

    if (argc != 3) {
        fprintf(stderr, "usage: weather TABLE REPORT\n");
        return 1;
    }
    FILE *in = open_or_complain(argv[1], "r");
    if (in == NULL) {
        return 1;
    }
    int n = read_days(in, d, MAX_DAYS);
    fclose(in);
    if (n == 0) {
        fprintf(stderr, "weather: %s has no days\n", argv[1]);
        return 1;
    }
    FILE *out = open_or_complain(argv[2], "w");
    if (out == NULL) {
        return 1;
    }
    write_report(out, d, n);
    if (fclose(out) != 0) {
        fprintf(stderr, "weather: %s was not written completely\n", argv[2]);
        return 1;
    }
    return 0;
}
