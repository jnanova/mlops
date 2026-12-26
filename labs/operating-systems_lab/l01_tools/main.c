/* main.c: gradecount, the products of the table counted by Nutri-Score grade.
 *     ./gradecount FILE.csv
 * prints, for each grade, the number of products, the mean energy, and the most energy-dense product. */
#include "fields.h"
#include "stats.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: %s FILE.csv\n", argv[0]);
        return 2;
    }
    FILE *f = fopen(argv[1], "r");
    if (f == NULL) {
        perror(argv[1]);
        return 1;
    }
    struct stats st;
    stats_init(&st);
    char *line = NULL;                  /* getline allocates the buffer and grows it as needed */
    size_t cap = 0;
    char *fields[NCOLS] = {0};
    long nline = 0, bad = 0;
    while (getline(&line, &cap, f) != -1) {
        if (++nline == 1)
            continue;                   /* the header */
        /* TODO 1.4: Skip (and count) a line that does not have all 34 fields, instead of crashing on it */
        split_fields(line, fields, NCOLS);
        stats_add(&st, fields[COL_GRADE][0], fields[COL_ENERGY], fields[COL_NAME]);
    }
    free(line);
    fclose(f);
    printf("gradecount: %ld products, %ld bad lines\n", nline - 1 - bad, bad);
    printf("grade  products  mean kcal  most energy-dense product\n");
    for (int g = 0; g < NGRADES; g++) {
        if (st.n_energy[g] == 0) {
            printf("  %c    %7ld          -\n", grade_letter(g), st.n[g]);
            continue;
        }
        printf("  %c    %7ld     %6.1f  %.0f kcal, %s\n", grade_letter(g), st.n[g],
               st.sum_kcal[g] / st.n_energy[g], st.max_kcal[g], st.max_name[g]);
    }
    stats_free(&st);
    return 0;
}
