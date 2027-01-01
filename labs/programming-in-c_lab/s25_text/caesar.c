/* caesar.c: a shift cipher, and how to break it.    ./caesar 3 < plain.txt > secret.txt    ./caesar break < secret.txt */
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Shifts every letter of s by k places (0 to 25) in the alphabet. All other characters stay as they are. */
void shift(char s[], int k)
{
    /* TODO 25.5: small and capital letters; the last letters go on at the beginning (Session 6) */
    (void)s; (void)k;
}

/* The shift with which s was probably made: its most frequent letter stands for e. */
int guess_shift(const char s[])
{
    /* TODO 25.6: count the letters, find the most frequent one, and compute its distance from e */
    return -s[0];
}

int main(int argc, char *argv[])
{
    static char text[100000];
    size_t n = fread(text, 1, sizeof text - 1, stdin);     /* the whole input as one string (Session 38) */

    text[n] = '\0';
    if (argc != 2) {
        fprintf(stderr, "usage: caesar SHIFT   or   caesar break\n");
        return 1;
    }
    if (strcmp(argv[1], "break") == 0) {
        int k = guess_shift(text);
        fprintf(stderr, "The text was shifted by %d.\n", k);
        shift(text, (26 - k) % 26);
    } else {
        shift(text, atoi(argv[1]) % 26);
    }
    printf("%s", text);
    return 0;
}
