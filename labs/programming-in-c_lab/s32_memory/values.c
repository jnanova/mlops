/* values.c: an array whose size is known only when the program runs.
 * The input: the number of values, then the values.
 */
#include <stdio.h>
#include <stdlib.h>

/* An array of n elements, all equal to x, or NULL if there is no memory or n is not positive. */
double *new_array(int n, double x)
{
    /* TODO 32.3: malloc wants the number of bytes: n times the size of one element */
    (void)n; (void)x; return NULL;
}

int main(void)
{
    int n;

    if (scanf("%d", &n) != 1) {
        return 1;
    }
    double *a = new_array(n, 0);
    if (a == NULL) {
        fprintf(stderr, "values: no memory for %d values\n", n);
        return 1;
    }
    for (int i = 0; i < n; i++) {
        scanf("%lf", &a[i]);
    }
    for (int i = n - 1; i >= 0; i--) {
        printf("%g ", a[i]);
    }
    printf("\n");
    free(a);
    return 0;
}
