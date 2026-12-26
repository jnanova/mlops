/* test_edit.c: tests of edit.c (Session 23). The random tests use the same seeds as test_edit.py and must find the
 * same totals. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bench.h"
#include "edit.h"
#include "labtest.h"
#include "rng.h"

static int D[64 * 64];
static char ops[128];

/* 1 if ops turns a into b: '=' on equal bytes, 'S' on different ones, 'D' and 'I' step through one string only,
 * both strings are used up, and d of the columns are not '=' */
static int valid(const char *a, const char *b, const char *ops, int d) {
    int i = 0, j = 0, cost = 0;
    for (const char *p = ops; *p; p++) {
        if (*p == '=' || *p == 'S') {
            if (a[i] == '\0' || b[j] == '\0' || (a[i] == b[j]) != (*p == '='))
                return 0;
            i++;
            j++;
        } else if (*p == 'D') {
            if (a[i++] == '\0')
                return 0;
        } else if (*p == 'I') {
            if (b[j++] == '\0')
                return 0;
        } else {
            return 0;
        }
        cost += *p != '=';
    }
    return a[i] == '\0' && b[j] == '\0' && cost == d;
}

static void random_dna(char *s, int len) {
    for (int i = 0; i < len; i++) {
        int r = (int)rng_below(4);
        s[i] = "acgt"[r];
    }
    s[len] = '\0';
}

static int dist(const char *a, const char *b) {
    return edit_table(a, b, D);
}

int main(void) {
    /* the example of Lecture 34: kitten to sitting takes 3 edits, s for k, i for e and an inserted g */
    CHECK_INT(edit_table("kitten", "sitting", D), 3);
    CHECK_INT(D[1 * 8 + 1], 1);
    CHECK_INT(D[6 * 8 + 6], 2);
    CHECK_INT(edit_align(D, "kitten", "sitting", ops), 7);
    CHECK_STR(ops, "S===S=I");
    CHECK_INT(edit_two_rows("kitten", "sitting"), 3);

    /* two more pairs: the alignment must be valid, and two rows must agree with the table */
    CHECK_INT(edit_table("intention", "execution", D), 5);
    edit_align(D, "intention", "execution", ops);
    CHECK(valid("intention", "execution", ops, 5));
    CHECK_INT(edit_table("sunday", "saturday", D), 3);
    edit_align(D, "sunday", "saturday", ops);
    CHECK_STR(ops, "=II=S===");
    CHECK_INT(edit_two_rows("intention", "execution"), 5);

    /* empty strings */
    CHECK_INT(edit_table("", "abc", D), 3);
    edit_align(D, "", "abc", ops);
    CHECK_STR(ops, "III");
    CHECK_INT(edit_table("abc", "", D), 3);
    edit_align(D, "abc", "", ops);
    CHECK_STR(ops, "DDD");
    CHECK_INT(edit_table("", "", D), 0);
    CHECK_INT(edit_align(D, "", "", ops), 0);
    CHECK_INT(edit_two_rows("", "abc") + edit_two_rows("abc", ""), 6);

    /* random strings of DNA of lengths 0 to 12: two rows agree with the table, the alignment is valid, and the
       distance has the properties of a distance */
    char a[16], b[16], c[16];
    long long total = 0;
    int bad = 0;
    rng_seed(88);
    for (int t = 0; t < 300; t++) {
        random_dna(a, (int)rng_below(13));
        random_dna(b, (int)rng_below(13));
        random_dna(c, (int)rng_below(13));
        int m = (int)strlen(a), n = (int)strlen(b);
        int d = edit_table(a, b, D);
        edit_align(D, a, b, ops);
        if (!valid(a, b, ops, d) || edit_two_rows(a, b) != d || dist(b, a) != d)
            bad++;
        if (d < abs(m - n) || d > (m > n ? m : n) || dist(a, c) > d + dist(b, c))
            bad++;
        total += d;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 1854);
    CHECK_INT(heap_now, 0);
    return report("test_edit");
}
