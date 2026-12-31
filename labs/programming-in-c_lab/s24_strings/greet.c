/* greet.c: reads a whole line, with its spaces, and without writing past the end of the array. */
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

/* Reads one line into line, without the '\n' at its end. Returns false at the end of the input. */
bool read_line(char line[], int size)
{
    /* TODO 24.5: use fgets; then replace the '\n', if there is one, by '\0' */
    line[0] = '\0'; return size < 0;
}

int main(void)
{
    char name[40];

    printf("Your full name: ");
    if (read_line(name, 40)) {
        printf("Good morning, %s!\n", name);
        printf("Your name has %zu characters.\n", strlen(name));
    }
    return 0;
}
