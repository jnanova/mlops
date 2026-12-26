/* stats.c: the statistics of stats.h. */
#include "stats.h"
#include "todo.h"
#include <stdlib.h>
#include <string.h>

int grade_index(char g) {
    return (g >= 'a' && g <= 'e') ? g - 'a' : 5;
}

char grade_letter(int i) {
    return i < 5 ? (char)('a' + i) : '-';
}

void stats_init(struct stats *s) {
    memset(s, 0, sizeof *s);            /* all counts and sums 0, all names NULL */
}

void keep_name(char **slot, const char *name) {
    /* TODO 1.5: Free the copy of the old name before keeping a copy of the new one */
    *slot = strdup(name);
}

void stats_add(struct stats *s, char grade, const char *energy, const char *name) {
    /* TODO 1.3: Count the product in its grade; if its energy is given, add it to the sum and note the largest */
    (void)s; (void)grade; (void)energy; (void)name;
    TODO("1.3");
}

void stats_free(struct stats *s) {
    /* TODO 1.6: Free every copy of a name that the statistics still hold */
    (void)s;
}
