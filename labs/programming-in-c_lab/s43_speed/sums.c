/* sums.c: adds the elements of a large matrix in two orders, and measures the time.    ./sums 4000 */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

/* The time in seconds that the program has used the processor so far. */
double seconds(void)
{
    /* TODO 43.1: clock() counts in parts of a second; CLOCKS_PER_SEC of them are one second */
    (void)clock; return 0;
}

/* The sum of all elements of an n x n matrix that lies in a, one row after the other. */
double sum_by_rows(const float *a, int n)
{
    /* TODO 43.2: the inner loop goes along a row; in sum_by_columns it goes down a column */
    (void)a; return -n;
}

double sum_by_columns(const float *a, int n)
{
    /* TODO 43.3: only the order of the two loops is different */
    (void)a; return -n;
}

int main(int argc, char *argv[])
{
    int n = argc > 1 ? atoi(argv[1]) : 1000;
    float *a = n > 0 ? malloc((size_t)n * n * sizeof *a) : NULL;

    if (a == NULL) {
        fprintf(stderr, "sums: no memory for %d x %d elements\n", n, n);
        return 1;
    }
    for (size_t k = 0; k < (size_t)n * n; k++) {
        a[k] = k % 10;
    }
    double t0 = seconds(), r = sum_by_rows(a, n), t1 = seconds(), c = sum_by_columns(a, n), t2 = seconds();
    printf("sums:       %.0f and %.0f\n", r, c);
    fprintf(stderr, "by rows:    %.3f s\nby columns: %.3f s\n", t1 - t0, t2 - t1);
    free(a);
    return 0;
}
