/* macros.c: three macros with mistakes. */
#include <stdio.h>

/* TODO 40.3: repair the macros SQUARE and DOUBLE; replace MAX by a function, larger */
#define SQUARE(x) x * x
#define DOUBLE(x) (x) + (x)
#define MAX(a, b) ((a) > (b) ? (a) : (b))
#define larger(a, b) MAX(a, b)

int main(void)
{
    int n = 3, i = 5;

    printf("SQUARE(n + 1) = %d\n", SQUARE(n + 1));
    printf("10 * DOUBLE(n) = %d\n", 10 * DOUBLE(n));
    printf("larger(i++, 4) = %d", larger(i++, 4));
    printf(", and now i = %d\n", i);
    return 0;
}
