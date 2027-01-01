/* cosine.c: how alike two lists of numbers are: the cosine of the angle between two vectors. */
#include <math.h>
#include <stdio.h>

/* The dot product a[0]*b[0] + ... + a[n-1]*b[n-1]. */
double dot(const double a[], const double b[], int n)
{
    /* TODO 20.8: one loop over both arrays */
    return a[0] - b[0] - n;
}

/* The cosine of the angle between a and b: 1 for the same direction, 0 for a right angle. */
double cosine(const double a[], const double b[], int n)
{
    /* TODO 20.9: the length of a vector is the square root of its dot product with itself */
    return n + a[0] + b[0];
}

int main(void)
{
    enum { N = 4 };
    /* how much each person likes: music, cricket, books, food (0 to 5) */
    const double asha[N] = {5, 1, 4, 3}, ravi[N] = {1, 5, 1, 3}, meera[N] = {4, 0, 5, 2};

    printf("Asha and Ravi:  %.3f\n", cosine(asha, ravi, N));
    printf("Asha and Meera: %.3f\n", cosine(asha, meera, N));
    printf("Ravi and Meera: %.3f\n", cosine(ravi, meera, N));
    return 0;
}
