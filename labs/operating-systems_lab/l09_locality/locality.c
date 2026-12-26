/* locality.c: locality of reference, and libraries loaded at run time (see locality.h). */
#include "locality.h"
#include "labutil.h"
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

double sum_rows(const float *m, int rows, int cols) {
    double s = 0;
    for (int i = 0; i < rows; i++)
        for (int j = 0; j < cols; j++)
            s += m[(size_t)i * cols + j];       /* the next float in memory: same cache line, mostly */
    return s;
}

double sum_cols(const float *m, int rows, int cols) {
    /* TODO 9.1: The same sum with the loops swapped: j outside, i inside (each step jumps a whole row) */
    (void)m; (void)rows; (void)cols;
    TODO("9.1");
}

int to_soa(const struct product *p, size_t n, struct soa *s) {
    /* TODO 9.2: Allocate one array of n floats for each nutrient; copy nutrient k of product i into nutr[k][i] */
    (void)p; (void)n; (void)s;
    TODO("9.2");
}

void free_soa(struct soa *s) {
    for (int k = 0; k < N_NUTR; k++)
        free(s->nutr[k]);
}

double mean_aos(const struct product *p, size_t n, int k) {
    double s = 0;
    size_t m = 0;
    for (size_t i = 0; i < n; i++)              /* 4 useful bytes in every 64-byte record */
        if (!isnan(p[i].nutr[k])) {
            s += p[i].nutr[k];
            m++;
        }
    return s / (double)m;
}

double mean_soa(const struct soa *s, int k) {
    double t = 0;
    size_t m = 0;
    for (size_t i = 0; i < s->n; i++)           /* every byte read is useful */
        if (!isnan(s->nutr[k][i])) {
            t += s->nutr[k][i];
            m++;
        }
    return t / (double)m;
}

void matmul_ijk(int n, const double *a, const double *b, double *c) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0;
            for (int k = 0; k < n; k++)
                s += a[i * n + k] * b[k * n + j];   /* b is read down a column: a stride of n doubles */
            c[i * n + j] = s;
        }
}

void matmul_ikj(int n, const double *a, const double *b, double *c) {
    memset(c, 0, (size_t)n * n * sizeof *c);
    /* TODO 9.3: Loops i, k, j: take r = a[i][k] once, then add r times row k of b into row i of c */
    (void)a; (void)b;
    TODO("9.3");
}

void matmul_blocked(int n, int bs, const double *a, const double *b, double *c) {
    memset(c, 0, (size_t)n * n * sizeof *c);
    /* TODO 9.4: For each block (ii, kk, jj) of size bs: the i, k, j loops of 9.3 inside it (mind the edges) */
    (void)bs; (void)a; (void)b;
    TODO("9.4");
}

void *load_scorer(const char *path, score_fn *fn, const char **name) {
    /* TODO 9.5: dlopen the library (RTLD_NOW); dlsym "score" and "score_name"; on any failure print dlerror, NULL */
    (void)path; (void)fn; (void)name;
    TODO("9.5");
}
