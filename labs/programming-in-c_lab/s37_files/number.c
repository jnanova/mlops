/* number.c: prints text files with a number in front of each line.    ./number FILE... */
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

/* Prints the file with numbered lines. Returns false, with a message, if it cannot be opened. */
bool number_file(const char name[])
{
    /* TODO 37.1: open the file, read it line by line with fgets, and close it */
    (void)name; (void)errno; (void)strerror; return false;
}

int main(int argc, char *argv[])
{
    int status = 0;

    if (argc < 2) {
        fprintf(stderr, "usage: number FILE...\n");
        return 1;
    }
    for (int i = 1; i < argc; i++) {
        if (!number_file(argv[i])) {
            status = 1;
        }
    }
    return status;
}
