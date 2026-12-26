#include <stdio.h>

int main(void) {
    int A[6] = {7, 3, 9, 1, 4, 8};
    double D[3] = {0.5, 1.5, 2.5};
    int M[3][4];
    printf("sizeof(int) = %zu, sizeof(double) = %zu\n", sizeof(int), sizeof(double));
    for (int i = 0; i < 6; i++)
        printf("A[%d] = %d at offset %td\n", i, A[i], (char *)&A[i] - (char *)&A[0]);
    for (int i = 0; i < 3; i++)
        printf("D[%d] = %.1f at offset %td\n", i, D[i], (char *)&D[i] - (char *)&D[0]);
    printf("M[2][1] is at offset %td = (2 * 4 + 1) * %zu\n",
           (char *)&M[2][1] - (char *)&M[0][0], sizeof(int));
    printf("*(A + 3) = %d, the same as A[3] = %d\n", *(A + 3), A[3]);
    return 0;
}
