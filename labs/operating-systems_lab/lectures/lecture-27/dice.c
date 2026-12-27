/* dice.c: three throws of a die, with a fixed seed */
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    srand(401);
    for (int i = 0; i < 3; i++)
        printf("throw %d: %d\n", i + 1, rand() % 6 + 1);
    return 0;
}
