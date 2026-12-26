#include <stdio.h>
#include <stdlib.h>

static unsigned long long state = 88172645463325252ULL;
static unsigned rnd(void) {                       /* xorshift64 */
    state ^= state << 13;
    state ^= state >> 7;
    state ^= state << 17;
    return (unsigned)(state >> 32);
}

/* The edit distance of a[0..m-1] and b[0..n-1], with two rows of n + 1 entries. */
static int edit_distance(const char *a, int m, const char *b, int n) {
    int *prev = malloc((n + 1) * sizeof *prev);
    int *cur = malloc((n + 1) * sizeof *cur);
    for (int j = 0; j <= n; j++)
        prev[j] = j;
    for (int i = 1; i <= m; i++) {
        cur[0] = i;
        for (int j = 1; j <= n; j++) {
            int best = prev[j - 1] + (a[i - 1] != b[j - 1]);  /* substitute or match */
            if (prev[j] + 1 < best)
                best = prev[j] + 1;                             /* delete a_i */
            if (cur[j - 1] + 1 < best)
                best = cur[j - 1] + 1;                          /* insert b_j */
            cur[j] = best;
        }
        int *t = prev;
        prev = cur;
        cur = t;
    }
    int d = prev[n];
    free(prev);
    free(cur);
    return d;
}

int main(void) {
    printf("kitten -> sitting: %d\n", edit_distance("kitten", 6, "sitting", 7));
    int n = 10000;
    const char *dna = "ACGT";
    char *a = malloc(n), *b = malloc(n), *r = malloc(n);
    for (int i = 0; i < n; i++) {
        a[i] = b[i] = dna[rnd() % 4];
        r[i] = dna[rnd() % 4];
    }
    for (int k = 0; k < 500; k++)                 /* 500 random substitutions in b */
        b[rnd() % n] = dna[rnd() % 4];
    int k = 0;
    for (int i = 0; i < n; i++)                   /* letters that now differ */
        k += (a[i] != b[i]);
    printf("a and b (%d letters differ): distance %d\n", k,
           edit_distance(a, n, b, n));
    printf("a and an unrelated string: distance %d\n", edit_distance(a, n, r, n));
    printf("entries computed for each pair: %lld; memory for two rows: %zu bytes\n",
           (long long)n * n, 2 * (n + 1) * sizeof(int));
    printf("the full table would need %lld bytes\n",
           (long long)(n + 1) * (n + 1) * (long long)sizeof(int));
    free(a);
    free(b);
    free(r);
    return 0;
}
