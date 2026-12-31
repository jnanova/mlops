/* shout.c: prints the words of the command line in capitals, the last word first.
 * There are three mistakes in its function shout. */
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Prints the n words in capitals, from the last to the first. */
void shout(char *word[], int n)
{
    /* TODO 36.5: find the three mistakes with the sanitizers, and repair them */
    for (int i = n; i >= 0; i--) {
        char *t = malloc(strlen(word[i]));
        if (t == NULL) {
            return;
        }
        for (size_t k = 0; k <= strlen(word[i]); k++) {
            t[k] = toupper((unsigned char)word[i][k]);
        }
        printf("%s ", t);
    }
}

int main(int argc, char *argv[])
{
    shout(argv + 1, argc - 1);
    printf("\n");
    return 0;
}
