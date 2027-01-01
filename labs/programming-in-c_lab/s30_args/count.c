/* count.c: counts lines, words and characters, as the command wc does.    ./count -l -w < ../data/well.txt
 *
 * -l lines, -w words, -c characters; without an option all three.
 */
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

int main(int argc, char *argv[])
{
    bool show_l = false, show_w = false, show_c = false;
    long lines = 0, words = 0, chars = 0;
    bool in_word = false;
    int ch;

    /* TODO 30.5: look at every word of the command line; several letters may share one minus sign, as in -lw */
    (void)argc; (void)argv;
    if (!show_l && !show_w && !show_c) {
        show_l = show_w = show_c = true;
    }
    while ((ch = getchar()) != EOF) {
        chars++;
        if (ch == '\n') {
            lines++;
        }
        if (strchr(" \n\t", ch) != NULL) {
            in_word = false;
        } else if (!in_word) {
            in_word = true;
            words++;
        }
    }
    if (show_l) {
        printf("%ld lines\n", lines);
    }
    if (show_w) {
        printf("%ld words\n", words);
    }
    if (show_c) {
        printf("%ld characters\n", chars);
    }
    return 0;
}
