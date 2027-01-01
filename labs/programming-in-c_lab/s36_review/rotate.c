/* rotate.c: moves the elements of an array to the left; the first ones go to the end. */
#include <stdio.h>
#include <stdlib.h>

/* Turns the order of the elements from *p up to, but not including, *end around. */
void reverse(int *p, int *end)
{
    while (p < end) {
        end--;
        int t = *p;
        *p = *end;
        *end = t;
        p++;
    }
}

/* Moves all n elements k places to the left, for 0 <= k <= n. */
void rotate(int a[], int n, int k)
{
    /* TODO 36.1: three calls of reverse are enough, and no second array is needed */
    (void)a; (void)n; (void)k;
}

int main(int argc, char *argv[])
{
    int day[7] = {1, 2, 3, 4, 5, 6, 7};
    int k = argc > 1 ? atoi(argv[1]) : 0;

    if (k < 0 || k > 7) {
        fprintf(stderr, "usage: rotate PLACES    (0 to 7)\n");
        return 1;
    }
    rotate(day, 7, k);
    for (int i = 0; i < 7; i++) {
        printf("%d ", day[i]);
    }
    printf("\n");
    return 0;
}
