/* bench_lcs.c: the longest common subsequence measured (Session 23): the table of the example of Lecture 34; the
 * differences between two versions of a text, line by line, as the program diff finds them; and the LCS of random
 * strings of DNA, with its time and the memory of its table. */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "lcs.h"
#include "rng.h"

#define NL 12                           /* the lines of the first version */
#define LW 4                            /* the words kept of each line */

static char lines[2 * NL + 8][128];     /* the distinct lines of both versions; line k has the code k + 1 */
static int nlines = 0;

/* the code of a line: one byte for each distinct line, so that two versions become two strings */
static char code_of(const char *s) {
    for (int k = 0; k < nlines; k++)
        if (strcmp(lines[k], s) == 0)
            return (char)(k + 1);
    strcpy(lines[nlines], s);
    return (char)(++nlines);
}

/* the first LW words of a line of the corpus */
static void first_words(const char *line, char *out) {
    int w = 0;
    const char *p = line;
    while (*p && *p != '\n') {
        if (*p == ' ' && ++w == LW)
            break;
        *out++ = *p++;
    }
    *out = '\0';
}

typedef struct {
    const char *x, *y;
    int *c;
} Job;

static void run_table(void *p) {
    Job *j = p;
    lcs_table(j->x, j->y, j->c);
}

static void random_dna(char *s, int len) {
    for (int i = 0; i < len; i++) {
        int r = (int)rng_below(4);
        s[i] = "acgt"[r];
    }
    s[len] = '\0';
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    static int c[64 * 64];
    static char z[64];
    const char *X = "ABCBDAB", *Y = "BDCABA";
    if (lcs_table(X, Y, c) != 4 || lcs_trace(c, X, Y, z) != 4 || strcmp(z, "BCBA") != 0) {
        printf("the LCS of ABCBDAB and BDCABA is not BCBA: write steps 23.1 and 23.2 first\n");
        return 1;
    }
    printf("the table of Lecture 34: c[i][j] for the first i letters of %s and the first\n"
           "j letters of %s\n      ", X, Y);
    for (int j = 0; Y[j]; j++)
        printf(" %c", Y[j]);
    printf("\n");
    for (int i = 0; i <= 7; i++) {
        printf("  %c ", i ? X[i - 1] : ' ');
        for (int j = 0; j <= 6; j++)
            printf(" %d", c[i * 7 + j]);
        printf("\n");
    }
    printf("an LCS, read back from the corner: %s\n", z);

    /* two versions of a text: the first NL lines of the corpus (their first LW words); the second version deletes,
       changes and adds lines at random */
    FILE *f = fopen("../data/corpus.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/corpus.txt\n");
        return 1;
    }
    char buf[4096], v1[NL][128], extra[NL][128];
    for (int i = 0; i < 100 + NL && fgets(buf, sizeof buf, f); i++) {
        if (i < NL)
            first_words(buf, v1[i]);
        else if (i >= 100)
            first_words(buf, extra[i - 100]);
    }
    fclose(f);
    char a[NL + 1], b[2 * NL + 1], tmp[128];
    int m = 0, n = 0;
    rng_seed(126);
    for (int i = 0; i < NL; i++) {
        a[m++] = code_of(v1[i]);
        int u = (int)rng_below(10);
        if (u < 2)
            continue;                                   /* deleted */
        if (u == 2) {                                   /* changed: its last word dropped */
            strcpy(tmp, v1[i]);
            *strrchr(tmp, ' ') = '\0';
            b[n++] = code_of(tmp);
        } else {
            b[n++] = code_of(v1[i]);
        }
        if (rng_below(6) == 0)
            b[n++] = code_of(extra[i]);                 /* a new line after it */
    }
    a[m] = b[n] = '\0';
    static int cd[(NL + 1) * (2 * NL + 1)];
    int L = lcs_table(a, b, cd);
    printf("\ntwo versions of a text, %d and %d lines, with %d lines in common; the differences as\n"
           "diff shows them, read back from the LCS table (-: first only, +: second only)\n", m, n, L);
    char mark[3 * NL], *which[3 * NL];
    int k = 0, i = m, j = n;
    while (i > 0 || j > 0) {            /* the walk of lcs_trace, keeping every line; ties go left, so that a */
        if (i > 0 && j > 0 && a[i - 1] == b[j - 1]) {           /* line removed is printed before a line added */
            mark[k] = ' ';
            which[k++] = lines[a[i - 1] - 1];
            i--;
            j--;
        } else if (j > 0 && (i == 0 || cd[i * (n + 1) + j - 1] >= cd[(i - 1) * (n + 1) + j])) {
            mark[k] = '+';
            which[k++] = lines[b[--j] - 1];
        } else {
            mark[k] = '-';
            which[k++] = lines[a[--i] - 1];
        }
    }
    while (k-- > 0)
        printf("  %c %s\n", mark[k], which[k]);

    /* random strings of DNA */
    printf("\nthe LCS of two random strings of DNA of n letters each; median of 3 runs\n");
    printf("%8s %8s %8s %12s %12s %12s\n", "n", "LCS", "LCS/n", "ms", "ns/entry", "table MB");
    static char x[4001], y[4001];
    rng_seed(92);
    for (int len = 250; len <= 4000; len *= 2) {
        random_dna(x, len);
        random_dna(y, len);
        int *t = cmalloc((size_t)(len + 1) * (size_t)(len + 1) * sizeof *t);
        if (t == NULL) {
            printf("out of memory\n");
            return 1;
        }
        Job job = {x, y, t};
        double s = best_of(3, run_table, &job);
        int l = lcs_table(x, y, t);
        printf("%8d %8d %8.3f %12.2f %12.2f %12.1f\n", len, l, (double)l / len, 1e3 * s,
               1e9 * s / ((double)(len + 1) * (len + 1)), 4.0 * (len + 1) * (len + 1) / 1e6);
        cfree(t);
    }
    printf("\n");
    return 0;
}
