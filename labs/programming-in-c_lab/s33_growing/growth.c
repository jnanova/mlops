/* growth.c: counts how many elements must be copied while an array grows to n elements.    ./growth 1000000 */
#include <stdio.h>
#include <stdlib.h>

/* The array has room for 1 element at first. When it is full, it grows by step elements. */
long long copies_by_step(int n, int step)
{
    /* TODO 33.2: follow only the sizes; each time the room grows, all elements in it are copied */
    (void)n; (void)step; return -1;
}

/* The same, but each time the room is doubled. */
long long copies_by_doubling(int n)
{
    /* TODO 33.3: only the change of the room is different */
    (void)n; return -1;
}

int main(int argc, char *argv[])
{
    int n = argc > 1 ? atoi(argv[1]) : 1000;

    printf("one more each time:  %lld copies\n", copies_by_step(n, 1));
    printf("100 more each time:  %lld copies\n", copies_by_step(n, 100));
    printf("twice as many:       %lld copies\n", copies_by_doubling(n));
    return 0;
}
