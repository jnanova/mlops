/* hanoi.c: the Towers of Hanoi. */
#include <stdio.h>

/* Moves n discs from the peg "from" to the peg "to", with the peg "spare" as a help.
 * Prints every move and returns the number of moves. */
long hanoi(int n, char from, char to, char spare)
{
    /* TODO 15.5: move n - 1 discs away, move the largest disc, and move the n - 1 discs onto it */
    (void)from; (void)to; (void)spare; return -n;
}

int main(void)
{
    int n;

    printf("Number of discs: ");
    scanf("%d", &n);
    printf("\n");
    printf("%ld moves\n", hanoi(n, 'A', 'C', 'B'));
    return 0;
}
