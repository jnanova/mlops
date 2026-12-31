#include <stdbool.h>
#include "labtest.h"
typedef struct { double *item; int n, room; } Stack;
void push(Stack *s, double x);
bool pop(Stack *s, double *x);

int main(void)
{
    Stack s = {NULL, 0, 0};
    double x = -1;
    if (STEP("35.2", "push")) {
        for (int i = 0; i < 100; i++) {
            push(&s, i * i);
        }
        CHECK_INT(s.n, 100);
        CHECK_INT(s.room, 128);
        CHECK(s.item != NULL && s.item[0] == 0 && s.item[99] == 9801);
    }
    if (STEP("35.3", "pop")) {
        double own[4] = {5, 6, 7, 8};
        Stack t = {own, 2, 4};
        CHECK(pop(&t, &x));
        CHECK_REAL(x, 6);
        CHECK(pop(&t, &x));
        CHECK_REAL(x, 5);
        CHECK(!pop(&t, &x));
        CHECK_INT(t.n, 0);
    }
    free(s.item);
    return RESULT();
}
