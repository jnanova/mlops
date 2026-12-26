/* rank.c: ranks the products by a score that a library chosen at run time computes (given; step 9.5).
 *     ./rank ./libscore_sugar.so [N]      the N (default 5) products with the highest score */
#include "locality.h"
#include "labutil.h"
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>

static double *scores;
static int by_score(const void *x, const void *y) {
    double a = scores[*(const size_t *)x], b = scores[*(const size_t *)y];
    return (a < b) - (a > b);           /* highest first */
}

int main(int argc, char **argv) {
    if (argc < 2)
        die("usage: rank LIBRARY.so [N]");
    int top = argc > 2 ? atoi(argv[2]) : 5;
    score_fn fn;
    const char *name;
    void *h = load_scorer(argv[1], &fn, &name);
    if (h == NULL)
        return 1;
    size_t n, len;
    struct product *p = prod_load("../data/products.bin", &n);
    char *names = names_load("../data/products.names", &len);
    scores = malloc(n * sizeof *scores);
    size_t *idx = malloc(n * sizeof *idx);
    for (size_t i = 0; i < n; i++) {
        scores[i] = fn(&p[i]);
        idx[i] = i;
    }
    qsort(idx, n, sizeof *idx, by_score);
    printf("the top %d by %s, from %s:\n", top, name, argv[1]);
    char buf[60];
    for (int r = 0; r < top && r < (int)n; r++)
        printf("  %6.1f  %s\n", scores[idx[r]], prod_name(&p[idx[r]], names, buf, sizeof buf));
    dlclose(h);
    free(scores);
    free(idx);
    free(p);
    free(names);
    return 0;
}
