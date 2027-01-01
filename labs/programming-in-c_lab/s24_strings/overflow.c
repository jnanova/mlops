/* overflow.c: a string that does not fit. Nothing is to be written here; run it with the sanitizer. */
#include <stdio.h>
#include <string.h>

int main(void)
{
    char name[8];
    char long_name[] = "Programming in C";

    strcpy(name, long_name);
    printf("%s\n", name);
    return 0;
}
