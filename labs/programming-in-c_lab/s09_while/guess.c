/* guess.c: a guessing game. The secret number is always the same, so that the program can be tested. */
#include <stdio.h>

int main(void)
{
    const int SECRET = 37;
    int guess, tries = 0;

    printf("I think of a number from 1 to 100.\n");
    /* TODO 9.4: ask until the guess is right, and say whether it is too small or too large */
    guess = SECRET;
    printf("%d\n", guess);
    printf("Right. Tries: %d\n", tries);
    return 0;
}
