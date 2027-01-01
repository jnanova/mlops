/* leak.c: prints the longest name. The result is right, but the program loses memory. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char *copy_string(const char s[])
{
    char *t = malloc(strlen(s) + 1);
    if (t != NULL) {
        strcpy(t, s);
    }
    return t;
}

int main(void)
{
    const char *const name[5] = {"Asha", "Ravi", "Lakshmi", "Meera", "Chandrasekhar"};
    char *longest = copy_string("");

    /* TODO 32.4: find the lost blocks with valgrind, and give each one back in time */
    for (int i = 0; i < 5; i++) {
        if (strlen(name[i]) > strlen(longest)) {
            longest = copy_string(name[i]);
        }
    }
    printf("%s\n", longest);
    return 0;
}
