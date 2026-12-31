/* precision.c: the digits of a float and of a double. */
#include <float.h>
#include <stdio.h>

int main(void)
{
    /* TODO 5.2: store 1/3 in a float and in a double, and add 1 to a large float */
    float f = 0, big = 0, next = 0;
    double d = 0;
    printf("float:  %.20f, about %d digits\n", f, FLT_DIG);
    printf("double: %.20f, about %d digits\n", d, DBL_DIG);
    printf("%.0f + 1 as a float: %.0f\n", big, next);
    return 0;
}
