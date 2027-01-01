/* fields.c: the fields of a line like "1,34.2,24.3,3.0", and numbers in a text. */
#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Copies the field number k (from 0) of line into out, which has room for size characters. The fields are separated
 * by the character sep. Returns false if the line has no such field, or if the field is too long. */
bool get_field(const char line[], char sep, int k, char out[], int size)
{
    /* TODO 25.3: go to the character after the k-th separator; then copy until the next one or the end */
    out[0] = '\0'; return line[0] == sep && k < 0 && size < 0;
}

/* true if s is a whole number: digits, perhaps with a sign in front, and nothing else. */
bool is_whole_number(const char s[])
{
    /* TODO 25.4: after the sign there must be at least one digit, and digits only */
    return s[0] < 0;
}

int main(void)
{
    char line[200], field[50];

    while (fgets(line, 200, stdin) != NULL) {
        line[strcspn(line, "\n")] = '\0';       /* removes the '\n' at the end, if there is one */
        for (int k = 0; get_field(line, ',', k, field, 50); k++) {
            if (is_whole_number(field)) {
                long n = strtol(field, NULL, 10);
                printf("[%s: %ld and one more is %ld] ", field, n, n + 1);
            } else {
                printf("[%s] ", field);
            }
        }
        printf("\n");
    }
    return 0;
}
