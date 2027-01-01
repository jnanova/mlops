/* count.c: counts the lines, words and characters of a text.    ./count < ../data/well.txt */
#include <stdio.h>

int main(void)
{
    int c;
    long lines = 0, words = 0, chars = 0;
    int in_word = 0;                    /* 1 while the last character belonged to a word */

    while ((c = getchar()) != EOF) {
        /* TODO 11.5: count every character, and count the new lines */
        /* TODO 11.6: count a word where it begins */
        words = in_word;
    }
    printf("%ld lines, %ld words, %ld characters\n", lines, words, chars);
    return 0;
}
