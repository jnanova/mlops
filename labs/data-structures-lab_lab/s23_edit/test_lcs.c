/* test_lcs.c: tests of lcs.c (Session 23). The random tests use the same seeds as test_lcs.py and must find the
 * same totals. */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "lcs.h"
#include "rng.h"

static int c[64 * 64];
static char z[64];

/* 1 if z is a subsequence of y */
static int is_subseq(const char *z, const char *y) {
    for (; *y; y++)
        if (*z == *y)
            z++;
    return *z == '\0';
}

/* the length of an LCS by trying every subsequence of x (strlen(x) <= 12), as a check */
static int lcs_brute(const char *x, const char *y) {
    int m = (int)strlen(x), best = 0;
    char s[16];
    for (unsigned set = 0; set < 1u << m; set++) {
        int k = 0;
        for (int i = 0; i < m; i++)
            if (set >> i & 1)
                s[k++] = x[i];
        s[k] = '\0';
        if (k > best && is_subseq(s, y))
            best = k;
    }
    return best;
}

static void random_dna(char *s, int len) {
    for (int i = 0; i < len; i++) {
        int r = (int)rng_below(4);
        s[i] = "acgt"[r];
    }
    s[len] = '\0';
}

int main(void) {
    /* the example of Lecture 34: an LCS of ABCBDAB and BDCABA has length 4, and the trace back gives BCBA; in row 1,
       the A of x first matches column 4 */
    CHECK_INT(lcs_table("ABCBDAB", "BDCABA", c), 4);
    CHECK_INT(c[1 * 7 + 3], 0);
    CHECK_INT(c[1 * 7 + 4], 1);
    CHECK_INT(c[7 * 7 + 6], 4);
    CHECK_INT(lcs_trace(c, "ABCBDAB", "BDCABA", z), 4);
    CHECK_STR(z, "BCBA");

    /* empty strings, equal strings, nothing in common */
    CHECK_INT(lcs_table("", "abc", c), 0);
    CHECK_INT(lcs_trace(c, "", "abc", z), 0);
    CHECK_STR(z, "");
    lcs_table("abc", "abc", c);
    lcs_trace(c, "abc", "abc", z);
    CHECK_STR(z, "abc");
    lcs_table("abc", "def", c);
    CHECK_INT(lcs_trace(c, "abc", "def", z), 0);
    CHECK_STR(z, "");

    /* random strings of DNA of lengths 0 to 12: the table against the search of all subsequences, and the string
       read back is a common subsequence of that length */
    char x[16], y[16];
    long long total = 0;
    int bad = 0;
    rng_seed(87);
    for (int t = 0; t < 300; t++) {
        random_dna(x, (int)rng_below(13));
        random_dna(y, (int)rng_below(13));
        int L = lcs_table(x, y, c);
        int k = lcs_trace(c, x, y, z);
        if (L != lcs_brute(x, y) || k != L || (int)strlen(z) != L || !is_subseq(z, x) || !is_subseq(z, y))
            bad++;
        total += L;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 775);
    return report("test_lcs");
}
