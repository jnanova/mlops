/* edit.c: the edit distance by a table, a best alignment read back, and the distance in two rows (Session 23). */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "edit.h"

#define AT(i, j) D[(size_t)(i) * (size_t)(n + 1) + (size_t)(j)]

static int min3(int x, int y, int z) {
    int m = x < y ? x : y;
    return m < z ? m : z;
}

int edit_table(const char *a, const char *b, int *D) {
    int m = (int)strlen(a), n = (int)strlen(b);
    /* TODO 23.3: Row 0 and column 0: insertions and deletions from the empty prefix; then each entry is the least of the three ways to reach it */
    (void)min3;
    return AT(m, n);
}

int edit_align(const int *D, const char *a, const char *b, char *ops) {
    int m = (int)strlen(a), n = (int)strlen(b), k = 0;
    /* TODO 23.4: From (m, n) to (0, 0): up-left if the entry came from there (a match or a substitution), else up (a deletion) if it came from above, else left (an insertion); then reverse ops */
    (void)D; (void)m; (void)n;
    ops[k] = '\0';
    return k;
}

int edit_two_rows(const char *a, const char *b) {
    int m = (int)strlen(a), n = (int)strlen(b);
    int *prev = ccalloc((size_t)n + 1, sizeof *prev);
    int *cur = ccalloc((size_t)n + 1, sizeof *cur);
    if (prev == NULL || cur == NULL) {
        cfree(prev);
        cfree(cur);
        return -1;
    }
    /* TODO 23.5: prev holds row i-1 and cur row i: fill cur from prev as the table does, then swap the two pointers; at the end prev holds row m */
    (void)m;
    int d = prev[n];
    cfree(prev);
    cfree(cur);
    return d;
}

void edit_show(const char *a, const char *b, const char *ops) {
    int i = 0, j = 0;
    for (const char *p = ops; *p; p++)          /* a, with - for an insertion */
        printf("%c%s", *p == 'I' ? '-' : a[i++], p[1] ? " " : "\n");
    for (const char *p = ops; *p; p++)          /* b, with - for a deletion */
        printf("%c%s", *p == 'D' ? '-' : b[j++], p[1] ? " " : "\n");
    for (const char *p = ops; *p; p++)
        printf("%c%s", *p, p[1] ? " " : "\n");
}
