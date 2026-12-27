/* bugs.c: three memory errors, one chosen by the argument */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    int which = argc > 1 ? atoi(argv[1]) : 0;
    char *name = malloc(8);
    if (name == NULL)
        return 1;
    if (which == 1)
        strcpy(name, "Parle-G biscuit");    /* 16 bytes into a block of 8: a heap overflow */
    else
        strcpy(name, "Parle-G");
    printf("%s\n", name);
    free(name);
    if (which == 2)
        printf("%c\n", name[0]);            /* use after free */
    int *count = malloc(4 * sizeof *count);
    if (which == 3 && count[2] > 0)         /* an uninitialised read */
        printf("positive\n");
    free(count);
    printf("done %d\n", which);
    return 0;
}
