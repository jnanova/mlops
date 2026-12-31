/* sortargs.c: prints the words of the command line in the order of the alphabet. */
#include <stdio.h>
#include <string.h>

/* Sorts the n strings with insertion sort. Only the pointers change their places; the letters are not moved. */
void sort_strings(char *s[], int n)
{
    /* TODO 30.6: insertion sort of Session 21, with strcmp for the comparison */
    (void)s; (void)n;
}

int main(int argc, char *argv[])
{
    sort_strings(argv + 1, argc - 1);
    for (int i = 1; i < argc; i++) {
        printf("%s\n", argv[i]);
    }
    return 0;
}
