/* spell.c: prints the words of the input that are not in a list of known words.    ./spell < letter.txt */
#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

const char *known[] = {
    "the", "a", "and", "in", "is", "of", "to", "we", "rain", "water", "river", "well", "village", "came", "went",
    "full", "dry", "evening", "morning", "children", "our", "after", "ran", "was"
};
enum { KNOWN = sizeof known / sizeof known[0] };

/* For an array of strings: p and q are the addresses of two elements, and an element is a const char *. */
int compare_text(const void *p, const void *q)
{
    /* TODO 31.7: get the two strings, and let strcmp compare them */
    (void)p; (void)q; return 0;
}

/* Is the word in the array known, which is in the order of compare_text? */
bool is_known(const char word[])
{
    /* TODO 31.8: bsearch needs the address of an element that is like the one looked for: &word */
    (void)word; return false;
}

int main(void)
{
    char word[50];
    int len = 0, ch;

    qsort(known, KNOWN, sizeof known[0], compare_text);
    do {
        ch = getchar();
        if (ch != EOF && isalpha(ch) && len < 49) {
            word[len++] = tolower(ch);
        } else if (len > 0) {
            word[len] = '\0';
            if (!is_known(word)) {
                printf("%s\n", word);
            }
            len = 0;
        }
    } while (ch != EOF);
    return 0;
}
