/* strings.c: functions that make a new string in dynamic memory. The caller must free the result. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* A copy of s in its own memory, or NULL if there is no memory. */
char *copy_string(const char s[])
{
    /* TODO 32.1: ask malloc for the letters and the null character; look at the answer; copy */
    (void)s; return NULL;
}

/* The strings a and b, one after the other, in new memory; or NULL. */
char *join(const char a[], const char b[])
{
    /* TODO 32.2: how many characters does the result need? */
    (void)a; (void)b; return NULL;
}

int main(void)
{
    char *first = copy_string("rain"), *both = join("rain", "bow");

    if (first == NULL || both == NULL) {
        fprintf(stderr, "no memory\n");
        return 1;
    }
    first[0] = 'g';
    printf("%s %s\n", first, both);
    free(first);
    free(both);
    return 0;
}
