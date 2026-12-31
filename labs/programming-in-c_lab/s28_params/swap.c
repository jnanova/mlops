/* swap.c: a function that exchanges two variables of its caller. */
#include <stdio.h>

/* Exchanges the values of the two variables. */
void swap(int *a, int *b)
{
    /* TODO 28.1: the exchange of Session 2, with *a and *b */
    (void)a; (void)b;
}

/* Puts the values of the three variables in order, so that *a <= *b <= *c. */
void sort3(int *a, int *b, int *c)
{
    /* TODO 28.2: the three comparisons of Session 7, with calls of swap; a, b and c are addresses already */
    (void)a; (void)b; (void)c;
}

int main(void)
{
    int x, y, z;

    printf("Three whole numbers: ");
    scanf("%d %d %d", &x, &y, &z);
    swap(&x, &z);
    printf("%d %d %d\n", x, y, z);
    sort3(&x, &y, &z);
    printf("%d %d %d\n", x, y, z);
    return 0;
}
