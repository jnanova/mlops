/* dump.c: shows the bytes of a file in hexadecimal and as characters.    ./dump FILE */
#include <ctype.h>
#include <stdio.h>

/* Prints the file: 16 bytes in each line, the place of the first one in front, and the characters at the end. */
void dump(FILE *f)
{
    /* TODO 38.1: fread fills a buffer of 16 bytes and says how many it has read */
    (void)f; (void)isprint;
}

int main(int argc, char *argv[])
{
    FILE *f = argc == 2 ? fopen(argv[1], "rb") : NULL;

    if (f == NULL) {
        fprintf(stderr, "usage: dump FILE    (the file must exist)\n");
        return 1;
    }
    dump(f);
    fclose(f);
    return 0;
}
