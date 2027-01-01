/* replace.c: a new string in which each c is replaced by another string. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* The string s with the string with in place of each character c, in new memory; or NULL. */
char *replace(const char s[], char c, const char with[])
{
    /* TODO 36.3: go through s twice: first to find the length of the result, then to write it */
    (void)s; (void)c; (void)with; return NULL;
}

int main(void)
{
    char *t = replace("bread & butter & jam", '&', "and");

    if (t != NULL) {
        printf("%s\n", t);
    }
    free(t);
    return 0;
}
