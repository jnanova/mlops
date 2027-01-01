/* root.c: a square root with Newton's method, and a macro that shows its steps if you want.
 *
 *     gcc -std=c11 -Wall -Wextra root.c -o root             the usual program
 *     gcc -std=c11 -Wall -Wextra -DDEBUG root.c -o root     the program with messages
 */
#include <stdio.h>
#include <stdlib.h>

/* TODO 40.4: if DEBUG is defined, TRACE(x) prints file, line, the text of x and its value; otherwise it does nothing */
#define TRACE(x) ((void)0)

/* The square root of a, for a > 0. */
double root(double a)
{
    double x = a > 1 ? a : 1, old;

    do {
        old = x;
        x = (x + a / x) / 2;
        TRACE(x);
    } while (x < old);
    return x;
}

int main(int argc, char *argv[])
{
    if (argc != 2) {
        fprintf(stderr, "usage: root NUMBER\n");
        return 1;
    }
    printf("%.10g\n", root(strtod(argv[1], NULL)));
    return 0;
}
