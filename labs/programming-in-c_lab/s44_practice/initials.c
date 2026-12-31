/* initials.c: the initials of a name.    ./initials "sri aurobindo ghose" */
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* The first letters of the words of s in capitals, each with a full stop after it, in new memory: "A. B." has a space
 * between two initials. NULL if there is no memory. The caller must free the result. */
char *initials(const char s[])
{
    /* TODO 44.2: each word needs at most three characters; when does a new word begin? */
    (void)s; (void)strlen; (void)toupper; return NULL;
}

int main(int argc, char *argv[])
{
    for (int i = 1; i < argc; i++) {
        char *t = initials(argv[i]);
        if (t != NULL) {
            printf("%s\n", t);
        }
        free(t);
    }
    return 0;
}
