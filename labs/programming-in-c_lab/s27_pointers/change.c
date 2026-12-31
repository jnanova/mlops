/* change.c: variables changed through a pointer. */
#include <stdio.h>

int main(void)
{
    int apples, pears;
    int *p = NULL;

    printf("Apples and pears: ");
    scanf("%d %d", &apples, &pears);
    /* TODO 27.1: let p point to apples, and add 10 to apples through p */
    printf("apples %d, pears %d\n", apples, pears);
    /* TODO 27.2: let p point to the smaller of the two, and double it through p */
    (void)p;
    printf("apples %d, pears %d\n", apples, pears);
    return 0;
}
