/* bench_expr.c: converting and evaluating long expressions (Session 7). The expressions come from the lab's
 * generator, so bench_expr.py makes the same ones and must print the same values and depths. */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "rng.h"
#include "expr.h"

/* An infix expression of n numbers 1 .. 9 joined by + and -, with random parentheses. */
static char *make_expr(size_t n, unsigned seed) {
    char *s = cmalloc(12 * n + 16), *o = s;
    size_t depth = 0;
    rng_seed(seed);
    for (size_t i = 0; i < n; i++) {
        if (rng_below(4) == 0) {
            *o++ = '(';
            depth++;
        }
        *o++ = (char)('1' + rng_below(9));
        if (depth > 0 && rng_below(3) == 0) {
            *o++ = ')';
            depth--;
        }
        if (i + 1 < n) {
            strcpy(o, rng_below(2) ? " + " : " - ");
            o += 3;
        }
    }
    while (depth-- > 0)
        *o++ = ')';
    *o = '\0';
    return s;
}

typedef struct { const char *in; char *post; long long val; size_t depth; } Job;

static void run(void *arg) {
    Job *j = arg;
    to_postfix(j->in, j->post);
    eval_postfix(j->post, &j->val, &j->depth);
}

int main(void) {
    printf("%9s %12s %8s %10s\n", "numbers", "value", "depth", "ns/number");
    size_t sizes[] = {10000, 100000, 1000000};
    for (int k = 0; k < 3; k++) {
        size_t n = sizes[k];
        Job j = {make_expr(n, 7), NULL, 0, 0};
        j.post = cmalloc(2 * strlen(j.in) + 1);
        double t = best_of(5, run, &j);
        printf("%9zu %12lld %8zu %10.1f\n", n, j.val, j.depth, 1e9 * t / n);
        cfree(j.post);
        cfree((char *)j.in);
    }
    return 0;
}
