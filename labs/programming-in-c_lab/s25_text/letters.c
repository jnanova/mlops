/* letters.c: how often each letter occurs in a text, and its longest word.    ./letters < ../data/well.txt */
#include <ctype.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    enum { MAX_WORD = 100 };
    int count[26] = {0};
    int letters = 0;
    char word[MAX_WORD], longest[MAX_WORD] = "";

    while (scanf("%99s", word) == 1) {      /* one word in each round; at most 99 characters */
        /* TODO 25.1: count every letter of the word; tolower(ch) - 'a' is a number from 0 to 25 */
        (void)isalpha(' ');
        /* TODO 25.2: remember the word if it is longer than the longest so far */
        (void)longest;
    }
    printf("%d letters, longest word: %s\n", letters, longest);
    for (int k = 0; k < 26; k++) {
        if (count[k] > 0) {
            printf("%c %4d  %4.1f %%\n", 'a' + k, count[k], 100.0 * count[k] / letters);
        }
    }
    return 0;
}
