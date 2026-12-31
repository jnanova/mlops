/* order.c: the sorting function of the library, with an order that you choose. */
#include <stdio.h>
#include <stdlib.h>

/* For qsort: negative if *p comes before *q, 0 if they are equal, positive if *p comes after *q. */
int compare_int(const void *p, const void *q)
{
    /* TODO 31.5: turn the two addresses into const int *, and compare the values; do not subtract them */
    (void)p; (void)q; return 0;
}

int digit_sum(int n)
{
    int s = 0;
    for (; n > 0; n /= 10) {
        s += n % 10;
    }
    return s;
}

/* For qsort: the number with the larger sum of its digits comes first; with equal sums, the smaller number. */
int compare_digit_sum(const void *p, const void *q)
{
    /* TODO 31.6: compare the sums of the digits; if they are equal, let compare_int decide */
    (void)p; (void)q; return 0;
}

void show(const int a[], int n)
{
    for (int i = 0; i < n; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");
}

int main(void)
{
    int a[8] = {52, 7, 110, 34, 25, 9, 81, 43};

    qsort(a, 8, sizeof a[0], compare_int);
    show(a, 8);
    qsort(a, 8, sizeof a[0], compare_digit_sum);
    show(a, 8);
    return 0;
}
