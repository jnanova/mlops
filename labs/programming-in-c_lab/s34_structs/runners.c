/* runners.c: a table of runners as an array of structures.    ./runners < ../data/runners.txt */
#include <stdio.h>
#include <stdlib.h>

enum { MAX_RUNNERS = 200, NAME_LEN = 32 };

typedef struct {
    char name[NAME_LEN];
    double km, minutes;
} Runner;

/* Minutes for one kilometre. */
double pace(Runner r)
{
    return r.minutes / r.km;
}

/* Reads lines with a name, a distance and a time into r, at most max. Returns the number of runners. */
int read_runners(Runner r[], int max)
{
    /* TODO 34.5: three conversions in one scanf; the name is an array, the other two members need & */
    (void)r; (void)max; return 0;
}

/* The mean pace of all runners of one distance, or 0 if there is none. */
double mean_pace(const Runner r[], int n, double km)
{
    /* TODO 34.6: add and count only the elements with the right member km */
    (void)r; (void)n; (void)km; return -1;
}

/* For qsort: shorter distances first; for the same distance, the faster runner first. */
int compare_runner(const void *p, const void *q)
{
    /* TODO 34.7: a and b are copies of the two structures; compare km first, then minutes */
    (void)p; (void)q; return 0;
}

int main(void)
{
    static Runner r[MAX_RUNNERS];
    int n = read_runners(r, MAX_RUNNERS);

    printf("%d runners, mean pace over 10 km: %.2f minutes per km\n", n, mean_pace(r, n, 10));
    qsort(r, n, sizeof r[0], compare_runner);
    for (int i = 0; i < n; i++) {
        printf("%-10s %6.1f km %7.1f min %6.2f\n", r[i].name, r[i].km, r[i].minutes, pace(r[i]));
    }
    return 0;
}
