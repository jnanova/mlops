/* access.c: the access rights of a file, as chmod and ls -l write them. */
#include <stdio.h>

/* Prints rwx for the three lowest bits of x, with a - for a bit that is 0. */
void print_rwx(unsigned int x)
{
    /* TODO 16.6: r is worth 4, w is worth 2 and x is worth 1 */
    (void)x;
}

int main(void)
{
    unsigned int mode;

    printf("Access rights as an octal number: ");
    scanf("%o", &mode);
    print_rwx(mode >> 6);           /* the owner */
    print_rwx(mode >> 3);           /* the group */
    print_rwx(mode);                /* all others */
    printf("\n");
    return 0;
}
