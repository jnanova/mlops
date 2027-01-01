#include "labtest.h"
typedef struct { int rows, cols; double *a; } Matrix;
Matrix new_matrix(int rows, int cols, const double v[]);
double *at(const Matrix *m, int i, int j);
Matrix multiply(const Matrix *p, const Matrix *q);
Matrix layer(const Matrix *x, const Matrix *w, const double b[]);

int main(void)
{
    double v[] = {1, 2, 3, 4, 5, 6}, u[] = {1, 0, 0, 1, 1, -1}, b[] = {-5, 1};
    Matrix p = {2, 3, v}, q = {3, 2, u};
    if (STEP("35.5", "new_matrix")) {
        Matrix m = new_matrix(2, 3, v), z = new_matrix(3, 1, NULL);
        CHECK(m.rows == 2 && m.cols == 3 && m.a != NULL && m.a != v);
        CHECK(m.a != NULL && m.a[5] == 6);
        CHECK(z.a != NULL && z.a[2] == 0);
        free(m.a);
        free(z.a);
    }
    if (STEP("35.6", "at")) {
        CHECK(at(&p, 0, 0) == v);
        CHECK_REAL(*at(&p, 1, 0), 4);
        CHECK_REAL(*at(&p, 1, 2), 6);
        CHECK_REAL(*at(&q, 2, 1), -1);
    }
    if (STEP("35.7", "multiply")) {
        Matrix r = multiply(&p, &q);
        CHECK(r.rows == 2 && r.cols == 2);
        CHECK(r.a[0] == 4 && r.a[1] == -1 && r.a[2] == 10 && r.a[3] == -1);
        free(r.a);
    }
    if (STEP("35.8", "layer")) {
        Matrix r = layer(&p, &q, b);
        CHECK(r.a[0] == 0 && r.a[1] == 0 && r.a[2] == 5 && r.a[3] == 0);
        free(r.a);
    }
    return RESULT();
}
