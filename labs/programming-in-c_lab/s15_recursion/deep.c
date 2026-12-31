/* deep.c: a recursion that never ends. Nothing is to be written here; run it, and read what happens. */
#include <stdio.h>

int depth(int n)
{
    return depth(n + 1) + 1;
}

int main(void)
{
    printf("%d\n", depth(1));
    return 0;
}
