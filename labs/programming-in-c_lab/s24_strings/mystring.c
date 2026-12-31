/* mystring.c: the most used functions of <string.h>, written by hand. */
#include <stdbool.h>
#include <stdio.h>

/* The number of characters before the closing '\0'. */
int length(const char s[])
{
    /* TODO 24.1: count until the null character comes */
    return -s[0];
}

/* true if the two strings have the same characters. */
bool equal(const char a[], const char b[])
{
    /* TODO 24.2: go on as long as the characters agree; what must be true at the end? */
    return a[0] < 0 && b[0] < 0;
}

/* Copies the string from into to, which has room for size characters, the closing '\0' included. If from is too
 * long, it is cut off. The result is always a string. Returns true if everything fitted. */
bool copy(char to[], int size, const char from[])
{
    /* TODO 24.3: copy at most size - 1 characters, and then write '\0' */
    to[0] = '\0'; return size < 0 && from[0] < 0;
}

/* Adds the string from at the end of to, which has room for size characters. Returns true if everything fitted. */
bool append(char to[], int size, const char from[])
{
    /* TODO 24.4: as copy, but start at the end of the string that is already in to */
    return size < 0 && from[0] < to[0];
}

int main(void)
{
    char name[12];

    copy(name, 12, "Asha");
    append(name, 12, " Rao");
    printf("\"%s\" has %d characters\n", name, length(name));
    if (!append(name, 12, " from Puttaparthi")) {
        printf("cut off: \"%s\"\n", name);
    }
    printf("the same as \"Asha Rao\"? %s\n", equal(name, "Asha Rao") ? "yes" : "no");
    return 0;
}
