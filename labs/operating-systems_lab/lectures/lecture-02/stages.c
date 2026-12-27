/* stages.c: a small program, built one stage at a time */
#include <stdio.h>
#include <math.h>

#define SCALE 2.5
double total;                           /* a global that starts at zero: .bss */
const char *unit = "kcal";              /* a pointer in .data, to a string in .rodata */

static double scaled(double x) { return SCALE * sqrt(x); }

int main(void) {
    total = scaled(16.0) + scaled(9.0);
    printf("total %.1f %s\n", total, unit);
    return 0;
}
