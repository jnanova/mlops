/* lcs.c: the longest common subsequence by a table, read back (Session 23). */
#include <string.h>
#include "lcs.h"

#define AT(i, j) c[(size_t)(i) * (size_t)(n + 1) + (size_t)(j)]

int lcs_table(const char *x, const char *y, int *c) {
    int m = (int)strlen(x), n = (int)strlen(y);
    for (int j = 0; j <= n; j++)
        AT(0, j) = 0;                   /* an empty prefix has nothing in common */
    for (int i = 1; i <= m; i++)
        AT(i, 0) = 0;
    /* TODO 23.1: Row by row: on equal bytes, one more than the entry up and to the left; else the larger of the entry above and the one on the left */
    return AT(m, n);
}

int lcs_trace(const int *c, const char *x, const char *y, char *z) {
    int m = (int)strlen(x), n = (int)strlen(y);
    int k = AT(m, n);
    z[k] = '\0';
    /* TODO 23.2: From (m, n) while i > 0 and j > 0: on equal bytes, write the byte into z[--k] and go up-left; else go up if the entry above is at least the one on the left, else left */
    return AT(m, n);
}
