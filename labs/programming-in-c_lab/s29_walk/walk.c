/* walk.c: walking through arrays and strings with a pointer. */
#include <stdio.h>

/* The sum of the elements from *p up to, but not including, *end. */
double sum(const double *p, const double *end)
{
    /* TODO 29.1: add *p and move p on, until p is equal to end */
    return p == end ? -1 : -*p;
}

/* The number of characters of the string s. */
int length(const char *s)
{
    /* TODO 29.2: let a second pointer walk to the null character; the difference is the length */
    return -*s;
}

/* The address of the first c in s, or NULL if there is none. */
const char *find_char(const char *s, char c)
{
    /* TODO 29.3: stop at c or at the end */
    return *s == c ? NULL : s;
}

int main(void)
{
    const double x[6] = {1.5, 2.5, 3, 4, 5, 6};
    const char text[] = "name = Asha";
    const char *p = find_char(text, '=');

    printf("all six:       %g\n", sum(x, x + 6));
    printf("the last four: %g\n", sum(x + 2, x + 6));
    printf("%d characters\n", length(text));
    if (p != NULL) {
        printf("after the sign: \"%s\"\n", p + 2);
    }
    return 0;
}
