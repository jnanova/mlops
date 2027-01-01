/* palindrome.c: a palindrome reads the same from both ends. Spaces, signs and capitals do not count. */
#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

/* true if s is a palindrome. */
bool is_palindrome(const char s[])
{
    /* TODO 24.6: two indexes that move towards each other; jump over everything that is not a letter */
    return s[0] < 0;
}

int main(void)
{
    char line[200];

    while (fgets(line, 200, stdin) != NULL) {
        printf("%s: %s", is_palindrome(line) ? "yes" : "no ", line);
    }
    return 0;
}
