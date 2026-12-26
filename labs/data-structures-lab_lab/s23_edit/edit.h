/* edit.h: the edit distance, with a best alignment (Session 23). An insertion, a
 * deletion and a substitution cost 1 each. The strings may hold any bytes but 0. D is
 * a table of (m + 1) rows of n + 1 ints, where m = strlen(a), n = strlen(b). */
#ifndef EDIT_H
#define EDIT_H

/* Fills the table of Lecture 34: D[i * (n + 1) + j] is the edit distance of the first i
 * bytes of a and the first j bytes of b. Returns the edit distance of a and b. */
int edit_table(const char *a, const char *b, int *D);

/* A best alignment, read back from the table into ops (m + n + 1 bytes are enough), from
 * the first column to the last: '=' a match, 'S' a substitution, 'D' the deletion of a
 * byte of a, 'I' the insertion of a byte of b. Returns the number of columns. */
int edit_align(const int *D, const char *a, const char *b, char *ops);

/* The edit distance alone, in two rows of n + 1 ints; -1 if memory runs out. */
int edit_two_rows(const char *a, const char *b);

/* Prints the alignment ops of a and b in three lines: a, b and the operations. */
void edit_show(const char *a, const char *b, const char *ops);
#endif
