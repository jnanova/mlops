/* report.c: some statistics of the numbers in a file (Session 39).    ./report ../data/temperatures.txt */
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
    if (n > 0) {
        int k = largest(a, n);
        printf("%d values, mean %.2f, standard deviation %.2f\n",
               n, mean(a, n), deviation(a, n));
        printf("largest value %.1f at place %d\n", a[k], k + 1);
    }
    return 0;
}
