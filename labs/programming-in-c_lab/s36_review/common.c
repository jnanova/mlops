/* common.c: the numbers that two sorted lists have in common. */
#include <stdio.h>
#include <stdlib.h>

/* The numbers that are in a and also in b; both are in rising order, without repetitions. The result is a new array;
 * its number of elements goes to *n. NULL if there is no memory. The caller must free the array. */
int *common(const int a[], int na, const int b[], int nb, int *n)
{
    /* TODO 36.2: walk through both arrays as in merge; how large can the result be? */
    (void)a; (void)na; (void)b; (void)nb; *n = 0; return NULL;
}

int main(void)
{
    const int maths[7] = {101, 104, 105, 109, 112, 115, 120}, music[5] = {102, 104, 112, 113, 120};
    int n, *both = common(maths, 7, music, 5, &n);

    printf("%d students take both:", n);
    for (int i = 0; i < n; i++) {
        printf(" %d", both[i]);
    }
    printf("\n");
    free(both);
    return 0;
}
