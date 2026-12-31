/* twodigits.c: from two characters to one number. */
#include <stdio.h>

int main(void)
{
    char tens, ones;

    printf("A number of two digits: ");
    scanf(" %c%c", &tens, &ones);
    /* TODO 6.3: compute the number that the two characters show */
    int number = 0;
    printf("Twice %d is %d.\n", number, 2 * number);
    return 0;
}
