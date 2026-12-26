/* locality.h: locality of reference, and libraries loaded at run time (Lab 9).
 *
 *   sum_rows(m, r, c)          the sum of a row-major r x c matrix, row by row (given)
 *   sum_cols(m, r, c)          the same sum, column by column                                    (step 9.1)
 *   to_soa(p, n, &s)           the products as a structure of arrays: one array for each nutrient (step 9.2)
 *   matmul_ijk(n, a, b, c)     c = a b for n x n matrices, the textbook loop order (given)
 *   matmul_ikj(n, a, b, c)     the same product with the loops in the order i, k, j              (step 9.3)
 *   matmul_blocked(n, bs, ...) the same product, a bs x bs block at a time                        (step 9.4)
 *   load_scorer(path, &fn, &name)  opens a scoring library with dlopen and finds its two symbols (step 9.5)
 * Steps 9.6 and 9.7 are in mcount.c: a library that counts the calls to malloc and free of any program.
 */
#ifndef LOCALITY_H
#define LOCALITY_H
#include "product.h"
#include <stddef.h>

struct soa {
    size_t n;
    float *nutr[N_NUTR];        /* nutr[k][i] is nutrient k of product i */
};

double sum_rows(const float *m, int rows, int cols);
double sum_cols(const float *m, int rows, int cols);
int to_soa(const struct product *p, size_t n, struct soa *s);
void free_soa(struct soa *s);
double mean_aos(const struct product *p, size_t n, int k);
double mean_soa(const struct soa *s, int k);
void matmul_ijk(int n, const double *a, const double *b, double *c);
void matmul_ikj(int n, const double *a, const double *b, double *c);
void matmul_blocked(int n, int bs, const double *a, const double *b, double *c);

typedef double (*score_fn)(const struct product *p);
void *load_scorer(const char *path, score_fn *fn, const char **name);
#endif
