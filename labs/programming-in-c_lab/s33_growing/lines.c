/* lines.c: sorts the lines of a text of any length.    ./lines < ../data/well.txt */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Reads one line of any length and returns it as a new string without the end of the line.
 * Returns NULL at the end of the input. The caller must free the string. */
char *read_line(void)
{
    /* TODO 33.4: as read_all, with getchar; keep one place free for the null character */
    return NULL;
}

/* Reads all lines into a new array of strings, and stores their number in *n. */
char **read_lines(int *n)
{
    /* TODO 33.5: the elements of the growing array are now addresses of strings */
    *n = 0; return NULL;
}

/* Gives back the n strings and the array. */
void free_lines(char **line, int n)
{
    /* TODO 33.6: in which order? */
    (void)line; (void)n;
}

int compare_line(const void *p, const void *q)
{
    return strcmp(*(char *const *)p, *(char *const *)q);
}

int main(void)
{
    int n;
    char **line = read_lines(&n);

    if (n > 0) {
        qsort(line, n, sizeof line[0], compare_line);
    }
    for (int i = 0; i < n; i++) {
        printf("%s\n", line[i]);
    }
    free_lines(line, n);
    return 0;
}
