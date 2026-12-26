/* expr.c: a stack, matching brackets, postfix evaluation and the shunting-yard algorithm (Session 7). */
#include <ctype.h>
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "expr.h"

void st_init(Stack *s) {
    *s = (Stack){NULL, 0, 0, 0};
}

void st_free(Stack *s) {
    cfree(s->data);
    st_init(s);
}

int st_push(Stack *s, long long x) {
    if (s->n == s->cap) {                       /* the growth of Session 5 */
        size_t cap = s->cap ? 2 * s->cap : 8;
        long long *p = crealloc(s->data, cap * sizeof *p);
        if (p == NULL)
            return -1;
        s->data = p;
        s->cap = cap;
    }
    s->data[s->n++] = x;
    if (s->n > s->max_n)
        s->max_n = s->n;
    return 0;
}

int st_pop(Stack *s, long long *x) {
    if (s->n == 0)
        return -1;
    *x = s->data[--s->n];
    return 0;
}

long check_brackets(const char *s) {
    Stack st;
    st_init(&st);
    long result = -1;
    /* TODO 7.1: Push the index of each opening bracket; at a closing bracket pop and compare; check what is left */
    (void)s;
    st_free(&st);
    return result;
}

/* Applies the operator op to a and b; returns EXPR_DIV0 for a division by zero or a negative power. */
static int apply(char op, long long a, long long b, long long *r) {
    switch (op) {
    case '+': *r = a + b; return EXPR_OK;
    case '-': *r = a - b; return EXPR_OK;
    case '*': *r = a * b; return EXPR_OK;
    case '/':
        if (b == 0)
            return EXPR_DIV0;
        *r = a / b;
        return EXPR_OK;
    default:                                    /* '^' */
        if (b < 0)
            return EXPR_DIV0;
        *r = 1;
        while (b-- > 0)
            *r *= a;
        return EXPR_OK;
    }
}

static int is_op(char c) {
    return c != '\0' && strchr("+-*/^", c) != NULL;
}

int eval_postfix(const char *s, long long *val, size_t *depth) {
    Stack st;
    st_init(&st);
    int err = EXPR_OK;
    const char *p = s;
    while (err == EXPR_OK) {
        while (*p == ' ')
            p++;
        if (*p == '\0')
            break;
        if (isdigit((unsigned char)*p)) {       /* a number: push it */
            long long x = 0;
            while (isdigit((unsigned char)*p))
                x = 10 * x + (*p++ - '0');
            st_push(&st, x);
        } else if (is_op(*p) && (p[1] == ' ' || p[1] == '\0')) {
            /* TODO 7.2: An operator: pop the right operand, then the left one, apply the operator, push the result */
            (void)apply;
            p++;
        } else {
            err = EXPR_TOKEN;
        }
    }
    /* TODO 7.3: At the end exactly one value must be left: it is the value of the expression */
    (void)val;
    if (depth != NULL)
        *depth = st.max_n;
    st_free(&st);
    return err;
}

static int prec(char op) {
    return op == '^' ? 3 : (op == '*' || op == '/') ? 2 : 1;
}

int to_postfix(const char *s, char *out) {
    Stack ops;                                  /* operators and '(' waiting, as chars */
    st_init(&ops);
    char *o = out;
    int err = EXPR_OK;
    *o = '\0';
    for (const char *p = s; *p != '\0' && err == EXPR_OK; p++) {
        if (*p == ' ')
            continue;
        if (isdigit((unsigned char)*p)) {       /* a number goes straight to the output */
            while (isdigit((unsigned char)p[1]))
                *o++ = *p++;
            *o++ = *p;
            *o++ = ' ';
        } else if (is_op(*p)) {
            /* TODO 7.4: Pop to the output every operator that must be done first, then push this one */
            (void)prec;
        } else if (*p == '(') {
            st_push(&ops, '(');
        } else if (*p == ')') {
            /* TODO 7.5: Pop operators to the output down to the matching '(', which is dropped */
            err = EXPR_PAREN;
        } else {
            err = EXPR_TOKEN;
        }
    }
    /* TODO 7.6: At the end pop the remaining operators to the output; a '(' left means a missing ')' */
    if (o > out)
        o--;                                    /* drop the last space */
    *o = '\0';
    st_free(&ops);
    return err;
}
