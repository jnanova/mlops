/* matrix.c: a matrix type that owns its memory, and a small neural network computed with it. */
#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int rows, cols;
    double *a;                  /* rows x cols numbers, one row after the other */
} Matrix;

/* A new matrix; its elements are taken from the array v, or are 0 if v is NULL. */
Matrix new_matrix(int rows, int cols, const double v[])
{
    /* TODO 35.5: calloc for rows x cols numbers; stop the program if there is no memory */
    (void)v; Matrix m = {rows, cols, NULL}; return m;
}

/* The address of the element in row i and column j. */
double *at(const Matrix *m, int i, int j)
{
    /* TODO 35.6: i whole rows and j more elements lie in front of it */
    (void)i; (void)j; return m->a;
}

/* The product of p and q as a new matrix; the program stops if the sizes do not fit. */
Matrix multiply(const Matrix *p, const Matrix *q)
{
    /* TODO 35.7: the three loops of Session 22, with at(...) */
    (void)q; return new_matrix(p->rows, p->cols, NULL);
}

/* One layer of a network: x times the weights w, plus the bias b[j] in column j, negative results replaced by 0. */
Matrix layer(const Matrix *x, const Matrix *w, const double b[])
{
    /* TODO 35.8: multiply first; then go through the new matrix once */
    (void)w; (void)b; return new_matrix(x->rows, x->cols, NULL);
}

int main(void)
{
    const double inputs[] = {0, 0,   0, 1,   1, 0,   1, 1};
    const double weights1[] = {1, 1,   1, 1}, bias1[] = {0, -1};
    const double weights2[] = {1,   -2}, bias2[] = {0};

    Matrix x = new_matrix(4, 2, inputs), w1 = new_matrix(2, 2, weights1), w2 = new_matrix(2, 1, weights2);
    Matrix h = layer(&x, &w1, bias1), y = layer(&h, &w2, bias2);

    for (int i = 0; i < 4; i++) {
        printf("%g %g  ->  %g\n", *at(&x, i, 0), *at(&x, i, 1), *at(&y, i, 0));
    }
    free(x.a);
    free(w1.a);
    free(w2.a);
    free(h.a);
    free(y.a);
    return 0;
}
