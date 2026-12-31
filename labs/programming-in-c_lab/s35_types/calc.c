/* calc.c: a calculator with a stack. The operator stands after its two numbers:    3 4 + 2 x  is (3 + 4) x 2 */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double *item;               /* dynamic memory with place for room numbers */
    int n, room;                /* n of them are in use */
} Stack;

/* Puts x on top of the stack; the array grows when it is full. A stack begins as {NULL, 0, 0}. */
void push(Stack *s, double x)
{
    /* TODO 35.2: grow as in Session 33: with room 0, ask for 4 places, otherwise for twice as many */
    (void)s; (void)x;
}

/* Takes the top number off the stack and stores it in *x. Returns false if the stack is empty. */
bool pop(Stack *s, double *x)
{
    /* TODO 35.3: the inverse of push; the memory stays as it is */
    (void)s; (void)x; return false;
}

/* Works on one word: a number is pushed; + - x / take two numbers off and push the result. */
bool work(Stack *s, const char word[])
{
    /* TODO 35.4: which of the two numbers comes off first? */
    (void)s; (void)word; return false;
}

int main(int argc, char *argv[])
{
    Stack s = {NULL, 0, 0};
    double result;
    int status = 0;

    for (int i = 1; i < argc && status == 0; i++) {
        if (!work(&s, argv[i])) {
            fprintf(stderr, "calc: cannot use \"%s\"\n", argv[i]);
            status = 1;
        }
    }
    if (status == 0 && pop(&s, &result)) {
        printf("%g\n", result);
    }
    free(s.item);
    return status;
}
