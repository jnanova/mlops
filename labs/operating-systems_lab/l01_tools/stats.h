/* stats.h: the products counted by Nutri-Score grade, with the mean energy and the most energy-dense product. */
#ifndef STATS_H
#define STATS_H

enum { NGRADES = 6 };                   /* 'a' to 'e', and one more for "no grade" */

struct stats {
    long   n[NGRADES];                  /* products of each grade */
    long   n_energy[NGRADES];           /* of which give their energy */
    double sum_kcal[NGRADES];           /* the sum of their energy, kcal per 100 g */
    double max_kcal[NGRADES];           /* the largest energy seen */
    char  *max_name[NGRADES];           /* a copy (malloc'ed) of the name of that product, or NULL */
};

int  grade_index(char g);               /* 'a'..'e' -> 0..4; anything else -> 5 */
char grade_letter(int i);               /* 0..4 -> 'a'..'e'; 5 -> '-' */
void stats_init(struct stats *s);
void stats_add(struct stats *s, char grade, const char *energy, const char *name);
void keep_name(char **slot, const char *name);   /* frees the copy in *slot and keeps a copy of name */
void stats_free(struct stats *s);
#endif
