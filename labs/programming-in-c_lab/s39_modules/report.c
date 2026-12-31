/* report.c: some statistics of the numbers in a file.    ./report ../data/temperatures.txt */
#include <stdio.h>
#include "stats.h"

int main(int argc, char *argv[])
{
    enum { MAX = 1000 };
    static double a[MAX];
    int n = 0;

    FILE *f = argc == 2 ? fopen(argv[1], "r") : NULL;
    if (f == NULL) {
        fprintf(stderr, "usage: report FILE    (the file must exist)\n");
        return 1;
    }
    while (n < MAX && fscanf(f, "%lf", &a[n]) == 1) {
        n++;
    }
    fclose(f);
    /* TODO 39.4: for n > 0, print the number of values, mean and deviation; then the largest value and its place */
    return 0;
}
