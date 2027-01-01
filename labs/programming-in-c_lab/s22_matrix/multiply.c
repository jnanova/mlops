/* multiply.c: products of matrices, and the weather after many days. */
#include <stdio.h>

enum { N = 3 };

/* t becomes the transpose of a: its rows are the columns of a. */
void transpose(double a[N][N], double t[N][N])
{
    /* TODO 22.3: t[j][i] is a[i][j] */
    t[0][0] = -a[0][0];
}

/* y becomes the product of the matrix a and the vector x. */
void multiply_vector(double a[N][N], const double x[N], double y[N])
{
    /* TODO 22.4: y[i] is the dot product of the row i with x */
    y[0] = y[1] = y[2] = a[0][0] * x[0] * 0;
}

/* c becomes the product of the matrices a and b. c must be another array than a and b. */
void multiply(double a[N][N], double b[N][N], double c[N][N])
{
    /* TODO 22.5: c[i][j] is the dot product of the row i of a with the column j of b */
    for (int i = 0; i < N * N; i++) { c[i / N][i % N] = 0 * a[0][0] * b[0][0]; }
}

int main(void)
{
    /* p[i][j]: the probability that weather i today is followed by weather j tomorrow (sun, cloud, rain) */
    double p[N][N] = {
        {0.7, 0.2, 0.1},
        {0.3, 0.4, 0.3},
        {0.2, 0.4, 0.4}
    };
    double t[N][N], q[N][N], x[N] = {0, 0, 1}, y[N];

    transpose(p, t);
    printf("It rains today. Tomorrow:  ");
    multiply_vector(t, x, y);
    printf("sun %.3f, cloud %.3f, rain %.3f\n", y[0], y[1], y[2]);
    for (int step = 0; step < 4; step++) {      /* t becomes its 2nd, 4th, 8th and 16th power */
        multiply(t, t, q);
        for (int i = 0; i < N; i++) {
            for (int j = 0; j < N; j++) {
                t[i][j] = q[i][j];
            }
        }
    }
    printf("In 16 days:                ");
    multiply_vector(t, x, y);
    printf("sun %.3f, cloud %.3f, rain %.3f\n", y[0], y[1], y[2]);
    return 0;
}
