/* test_expr.c: tests of expr.c (Session 7). */
#include <string.h>
#include "labtest.h"
#include "bench.h"
#include "expr.h"

static long long V;                  /* the value of the last evaluation */

static int ev(const char *s) {
    V = 0;
    return eval_postfix(s, &V, NULL);
}

static const char *pf(const char *s) {
    static char out[256];
    return to_postfix(s, out) == EXPR_OK ? out : "error";
}

int main(void) {
    CHECK_INT(check_brackets("a[i] = f(b[j], {c})"), -1);
    CHECK_INT(check_brackets(""), -1);
    CHECK_INT(check_brackets("(]"), 1);                /* the wrong kind */
    CHECK_INT(check_brackets("x)"), 1);                /* nothing open */
    CHECK_INT(check_brackets("{[()()]"), 0);           /* the { is never closed */
    CHECK_INT(check_brackets("((a) (b"), 5);           /* the innermost bracket left open */
    CHECK_INT(check_brackets("{ [ ( ] ) }"), 6);

    CHECK_INT(ev("3 4 + 2 *"), EXPR_OK);
    CHECK_INT(V, 14);
    CHECK_INT(ev("5 1 2 + 4 * + 3 -"), EXPR_OK);
    CHECK_INT(V, 14);
    CHECK_INT(ev("2 3 2 ^ ^"), EXPR_OK);
    CHECK_INT(V, 512);
    CHECK_INT(ev("7 2 /"), EXPR_OK);
    CHECK_INT(V, 3);
    CHECK_INT(ev("0 7 - 2 /"), EXPR_OK);
    CHECK_INT(V, -3);                                 /* -7 / 2 truncates towards zero */
    CHECK_INT(ev("42"), EXPR_OK);
    CHECK_INT(V, 42);
    CHECK_INT(ev("1 +"), EXPR_FEW);
    CHECK_INT(ev(""), EXPR_FEW);
    CHECK_INT(ev("1 2"), EXPR_MANY);
    CHECK_INT(ev("1 0 /"), EXPR_DIV0);
    CHECK_INT(ev("1 x +"), EXPR_TOKEN);
    size_t depth = 0;
    eval_postfix("1 2 3 4 + + +", &V, &depth);
    CHECK_INT(depth, 4);

    CHECK_STR(pf("3 + 4 * 2"), "3 4 2 * +");
    CHECK_STR(pf("(3 + 4) * 2"), "3 4 + 2 *");
    CHECK_STR(pf("10 - 4 - 3"), "10 4 - 3 -");         /* left-associative */
    CHECK_STR(pf("2 ^ 3 ^ 2"), "2 3 2 ^ ^");           /* right-associative */
    CHECK_STR(pf("5 + ((1 + 2) * 4) - 3"), "5 1 2 + 4 * + 3 -");
    CHECK_STR(pf("((7))"), "7");
    CHECK_STR(pf("(1 + 2"), "error");
    CHECK_STR(pf("1 + 2)"), "error");
    char out[256];
    CHECK_INT(to_postfix("2 * (3 + 4) ^ 2 - 100 / 7", out), EXPR_OK);
    CHECK_INT(eval_postfix(out, &V, NULL), EXPR_OK);
    CHECK_INT(V, 84);                                 /* 2 * 49 - 14 */
    CHECK_INT(heap_now, 0);                           /* every stack was freed */
    return report("test_expr");
}
