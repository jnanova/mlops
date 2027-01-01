/* shift.c: moves a small letter forward in the alphabet, from z on to a. */
#include <stdio.h>

int main(void)
{
    char c;
    int places;

    printf("A small letter and a number from 0 to 25: ");
    scanf(" %c %d", &c, &places);
    /* TODO 6.4: compute the letter that is places further on */
    char moved = c;
    printf("%c moved by %d is %c\n", c, places, moved);
    return 0;
}
