/* jainidx.c: Jain's fairness index of the numbers given (given), built on step 9.1.
 *     ./jainidx X1 X2 ...
 */
#include "cc.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    double x[64];
    int n = 0;
    for (int i = 1; i < argc && n < 64; i++)
        x[n++] = atof(argv[i]);
    if (n == 0) {
        fprintf(stderr, "usage: %s X1 X2 ...\n", argv[0]);
        return 2;
    }
    printf("Jain's index of");
    for (int i = 0; i < n; i++)
        printf(" %.2f", x[i]);
    printf(": %.3f\n", jain(x, n));
    return 0;
}
