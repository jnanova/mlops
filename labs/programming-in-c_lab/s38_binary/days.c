/* days.c: records of equal length in a binary file.
 *     ./days ../data/weather.csv days.bin      writes the table as records
 *     ./days days.bin 17                       reads only the record of day 17
 */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int day;
    double tmax, tmin, rain;
} Day;

/* Writes the n records to a new file. */
bool save_days(const char name[], const Day d[], int n)
{
    /* TODO 38.2: fwrite gets the address of the array, the size of one element, their number, and the file */
    (void)name; (void)d; (void)n; return false;
}

/* Reads only the record with the index i, without reading the ones before it. */
bool load_day(const char name[], int i, Day *d)
{
    /* TODO 38.3: fseek moves to a place counted in bytes from the beginning of the file, SEEK_SET */
    (void)name; (void)i; (void)d; return false;
}

int read_table(const char name[], Day d[], int max)
{
    FILE *f = fopen(name, "r");
    char line[200];
    int n = 0;

    if (f == NULL) {
        return 0;
    }
    while (n < max && fgets(line, sizeof line, f) != NULL) {
        if (sscanf(line, "%d,%lf,%lf,%lf", &d[n].day, &d[n].tmax, &d[n].tmin, &d[n].rain) == 4) {
            n++;
        }
    }
    fclose(f);
    return n;
}

int main(int argc, char *argv[])
{
    enum { MAX = 366 };
    static Day d[MAX];              /* static: all bytes are 0, also the padding */

    if (argc != 3) {
        fprintf(stderr, "usage: days TABLE NEWFILE   or   days FILE DAY\n");
        return 1;
    }
    if (strstr(argv[1], ".csv") != NULL) {
        int n = read_table(argv[1], d, MAX);
        if (!save_days(argv[2], d, n)) {
            fprintf(stderr, "days: cannot write %s\n", argv[2]);
            return 1;
        }
        printf("%d records of %zu bytes written\n", n, sizeof d[0]);
    } else if (load_day(argv[1], atoi(argv[2]) - 1, &d[0])) {
        printf("day %d: %.1f to %.1f degrees, %.1f mm of rain\n", d[0].day, d[0].tmin, d[0].tmax, d[0].rain);
    } else {
        fprintf(stderr, "days: no record for day %s\n", argv[2]);
        return 1;
    }
    return 0;
}
