/* csv.h: one line of the products table split into its fields, and the numbers of the columns.
 * csv_split is the function written in Lab 1 (split_fields); from Lab 3 on it is given here. */
#ifndef CSV_H
#define CSV_H

/* Splits line in place into at most max fields; returns the number of fields, or -1 if there are more than max.
 * A field in double quotes may hold commas; the quotes are removed ("" inside quotes is one quote). The newline at
 * the end of the line, if any, is removed. */
int csv_split(char *line, char **fields, int max);

enum {                                  /* the 34 columns of products_r1.csv, numbered from 0 */
    COL_CODE = 0, COL_NAME = 1, COL_BRAND = 2, COL_QUANTITY = 4, COL_QUANTITY_UNIT = 5,
    COL_FOOD_GROUP = 8, COL_NOVA = 10, COL_GRADE = 11, COL_ENERGY = 13, COL_FAT = 16, COL_SATFAT = 17,
    COL_CARBS = 19, COL_SUGARS = 20, COL_FIBRE = 22, COL_PROTEIN = 23, COL_SALT = 24, COL_ADDITIVES = 25,
    NCOLS = 34
};
#endif
