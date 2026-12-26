/* expr.h: a stack in a growing array, and three uses of it: matching brackets, evaluating postfix expressions and
 * converting infix expressions to postfix (Session 7). Numbers are long long; '/' truncates towards zero, as in C. */
#ifndef EXPR_H
#define EXPR_H
#include <stddef.h>

typedef struct {
    long long *data;
    size_t n, cap;
    size_t max_n;           /* the largest n reached: the depth the stack needed */
} Stack;

void st_init(Stack *s);
void st_free(Stack *s);
int st_push(Stack *s, long long x);       /* -1 if memory ran out, else 0 */
int st_pop(Stack *s, long long *x);       /* -1 if the stack is empty, else 0 */

/* -1 if every bracket ( ) [ ] { } in s is matched; otherwise the index of the first bracket in error: a closing
 * bracket with no opening bracket or the wrong one, or, at the end, the innermost bracket left open. */
long check_brackets(const char *s);

enum { EXPR_OK = 0, EXPR_FEW = -1, EXPR_MANY = -2, EXPR_DIV0 = -3, EXPR_TOKEN = -4, EXPR_PAREN = -5 };

/* Evaluates a postfix expression of integers and the operators + - * / ^ separated by spaces, such as "3 4 + 2 *".
 * Puts the value in *val and returns EXPR_OK, or returns an error: too few operands for an operator (EXPR_FEW),
 * more than one value left (EXPR_MANY), division by zero (EXPR_DIV0) or a bad token (EXPR_TOKEN). If depth is not
 * NULL, *depth is the largest number of values on the stack. */
int eval_postfix(const char *s, long long *val, size_t *depth);

/* Writes the postfix form of the infix expression s (integers, + - * / ^ and parentheses) into out, tokens separated
 * by one space. ^ is right-associative and binds tighter than * and /, which bind tighter than + and -. Returns
 * EXPR_OK, EXPR_PAREN for unmatched parentheses or EXPR_TOKEN; out must have room for 2 * strlen(s) + 1 chars. */
int to_postfix(const char *s, char *out);
#endif
