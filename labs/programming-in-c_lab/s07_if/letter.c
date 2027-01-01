/* letter.c: turns a small letter into a capital and leaves every other character as it is. */
#include <stdio.h>

int main(void)
{
    printf("A character: ");
    int c = getchar();

    /* TODO 7.2: change c only if it is a small letter */
    putchar(c);
    putchar('\n');
    return 0;
}
