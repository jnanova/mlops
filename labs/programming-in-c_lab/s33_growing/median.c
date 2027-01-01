/* median.c: the median of any number of values from the input. The array grows when it is full. */
#include <stdio.h>
#include <stdlib.h>

/* Reads all numbers of the input into a new array, and stores their number in *n. NULL if there is no memory. */
double *read_all(int *n)
{
    /* TODO 33.1: begin with room for 4 elements; when they are used up, ask realloc for twice as many */
    *n = 0; return NULL;
}

int compare_double(const void *p, const void *q)
{
    double a = *(const double *)p, b = *(const double *)q;
    return (a > b) - (a < b);
}

int main(void)
{
    int n;
    double *a = read_all(&n);

    if (a == NULL) {
        fprintf(stderr, "median: no memory\n");
        return 1;
    }
    if (n > 0) {
        qsort(a, n, sizeof a[0], compare_double);
        printf("%d values, median %g\n", n, n % 2 == 1 ? a[n / 2] : (a[n / 2 - 1] + a[n / 2]) / 2);
    } else {
        printf("no values\n");
    }
    free(a);
    return 0;
}
