/* test_locality.c: the tests of Lab 9 (steps 9.1 to 9.7), in order. */
#include "locality.h"
#include "labutil.h"
#include <dlfcn.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "labtest.h"

static void test_cols(void) {
    SECTION("9.1 sum_cols");
    int r = 300, c = 700;
    float *m = malloc((size_t)r * c * sizeof *m);
    for (int i = 0; i < r; i++)
        for (int j = 0; j < c; j++)
            m[i * c + j] = (float)((i * 7 + j * 3) % 100);     /* whole numbers: every sum is exact */
    CHECK(sum_cols(m, r, c) == sum_rows(m, r, c));
    CHECK(sum_cols(m, 1, c) == sum_rows(m, 1, c));
    CHECK(sum_cols(m, r, 1) == sum_rows(m, r, 1));
    free(m);
}

static void test_soa(void) {
    SECTION("9.2 to_soa");
    size_t n;
    struct product *p = prod_load("../data/products.bin", &n);
    struct soa s;
    CHECK_INT(to_soa(p, n, &s), 0);
    CHECK_INT(s.n, n);
    CHECK_NEAR(s.nutr[N_SUGARS][324], 25.0, 1e-6);         /* Parle-G */
    int same = 1;
    for (int k = 0; k < N_NUTR; k++)
        same &= mean_soa(&s, k) == mean_aos(p, n, k);
    CHECK(same);
    free_soa(&s);
    free(p);
}

static int matmul_matches(int n, int which, int bs) {
    double *a = malloc((size_t)n * n * sizeof *a), *b = malloc((size_t)n * n * sizeof *b),
           *c1 = malloc((size_t)n * n * sizeof *c1), *c2 = malloc((size_t)n * n * sizeof *c2);
    srand(401);
    for (int i = 0; i < n * n; i++) {
        a[i] = rand() / (double)RAND_MAX - 0.5;
        b[i] = rand() / (double)RAND_MAX - 0.5;
    }
    matmul_ijk(n, a, b, c1);
    for (int i = 0; i < n * n; i++)
        c2[i] = 1e9;                    /* rubbish: the step must clear or overwrite c */
    if (which == 0)
        matmul_ikj(n, a, b, c2);
    else
        matmul_blocked(n, bs, a, b, c2);
    int ok = 1;
    for (int i = 0; i < n * n; i++)
        ok &= fabs(c1[i] - c2[i]) <= 1e-9;
    free(a); free(b); free(c1); free(c2);
    return ok;
}

static void test_ikj(void) {
    SECTION("9.3 matmul_ikj");
    CHECK(matmul_matches(1, 0, 0));
    CHECK(matmul_matches(67, 0, 0));
    CHECK(matmul_matches(128, 0, 0));
}

static void test_blocked(void) {
    SECTION("9.4 matmul_blocked");
    CHECK(matmul_matches(64, 1, 16));
    CHECK(matmul_matches(67, 1, 16));   /* 67 is not a multiple of 16: the edge blocks are smaller */
    CHECK(matmul_matches(100, 1, 64));
    CHECK(matmul_matches(10, 1, 64));   /* one block bigger than the matrix */
}

static void test_scorer(void) {
    SECTION("9.5 load_scorer");
    score_fn fn = NULL;
    const char *name = NULL;
    size_t n;
    struct product *p = prod_load("../data/products.bin", &n);
    void *h = load_scorer("./libscore_sugar.so", &fn, &name);
    CHECK(h != NULL && fn != NULL);
    CHECK_STR(name, "sugars (g per 100 g)");
    if (fn)
        CHECK_NEAR(fn(&p[324]), 25.0, 1e-6);
    if (h)
        dlclose(h);
    h = load_scorer("./libscore_protein.so", &fn, &name);
    CHECK(h != NULL);
    CHECK_STR(name, "protein (g per 100 kcal)");
    if (h)
        dlclose(h);
    fprintf(stderr, "(the next two lines are expected: a library that is not there, and one with no score)\n");
    CHECK(load_scorer("./libno_such_library.so", &fn, &name) == NULL);
    CHECK(load_scorer("libm.so.6", &fn, &name) == NULL);     /* a real library, but with no score in it */
    free(p);
}

static unsigned long counts[4];         /* malloc, calloc, realloc, free */

static int run_mcount(void) {
    fflush(stdout);
    if (system("LD_PRELOAD=./libmcount.so ./allocs > /dev/null 2> out_mcount.txt") != 0)
        return -1;
    FILE *f = fopen("out_mcount.txt", "r");
    int got = f ? fscanf(f, "mcount: %lu malloc, %lu calloc, %lu realloc, %lu free", &counts[0], &counts[1],
                         &counts[2], &counts[3]) : 0;
    if (f)
        fclose(f);
    unlink("out_mcount.txt");
    return got;
}

static void test_mcount(void) {
    SECTION("9.6 malloc in libmcount");
    CHECK_INT(run_mcount(), 4);
    CHECK(counts[0] >= 1000 && counts[0] <= 1010);     /* the program's 1000, and perhaps a few of libc's */
    SECTION("9.7 free in libmcount");
    CHECK(counts[3] >= 1000 && counts[3] <= 1010);
}

int main(void) {
    test_cols();
    test_soa();
    test_ikj();
    test_blocked();
    test_scorer();
    test_mcount();
    return report("test_locality");
}
