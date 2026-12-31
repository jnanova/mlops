/* tenth.c: what the computer stores for 0.1. */
#include <stdio.h>

int main(void)
{
    double x = 0.1;
    double y = 0.2;

    /* TODO 5.1: print x, y and x + y with 20 decimals, and the value of x + y == 0.3 */
    printf("%.1f %.1f\n", x, y);
    return 0;
}
