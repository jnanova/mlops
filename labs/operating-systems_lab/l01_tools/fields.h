/* fields.h: one line of a CSV file split into its fields. */
#ifndef FIELDS_H
#define FIELDS_H

/* Splits line in place into at most max fields and points fields[0..n-1] at them; returns n, or -1 if the line
 * has more than max fields. A field in double quotes may hold commas; the quotes are removed, and "" inside
 * quotes stands for one quote. The newline at the end of the line, if any, is removed first. */
int split_fields(char *line, char **fields, int max);

enum { COL_CODE = 0, COL_NAME = 1, COL_GRADE = 11, COL_ENERGY = 13, NCOLS = 34 };
#endif
