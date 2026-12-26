/* gradecount_par.c: counts the products of each Nutri-Score grade with K processes (given; step 13.3).
 *     ./gradecount_par K [CSV] */
#include "pipes.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    int k = argc > 1 ? atoi(argv[1]) : 4;
    const char *csv = argc > 2 ? argv[2] : "../data/products.csv";
    long c[6];
    double t0 = now_sec();
    if (count_by_grade_parallel(csv, k, c) < 0)
        die("gradecount_par: %s", csv);
    double t = now_sec() - t0;
    printf("%d process%s, %.1f ms:", k, k > 1 ? "es" : "", t * 1e3);
    for (int g = 0; g < 6; g++)
        printf("  %c %ld", g < 5 ? 'a' + g : '-', c[g]);
    printf("\n");
    return 0;
}
