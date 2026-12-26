/* lcs.h: the longest common subsequence (Session 23). The strings may hold any bytes
 * but 0. c is a table of (m + 1) rows of n + 1 ints, with m = strlen(x), n = strlen(y). */
#ifndef LCS_H
#define LCS_H

/* Fills the table of Lecture 34: c[i * (n + 1) + j] is the length of an LCS of the first
 * i bytes of x and the first j bytes of y. Returns the length of an LCS of x and y. */
int lcs_table(const char *x, const char *y, int *c);

/* Writes one LCS into z (with its '\0'), read back from the table, and returns its
 * length. Ties go up, as in Lecture 34, which gives BCBA for ABCBDAB and BDCABA. */
int lcs_trace(const int *c, const char *x, const char *y, char *z);
#endif
