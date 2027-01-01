/* addresses.c: where the variables of a program are. Nothing is to be written here. */
#include <stdio.h>

int main(void)
{
    int a = 5;
    double x = 2.5;
    int v[3] = {10, 20, 30};
    int *p = &a;

    printf("a    is at %p and holds %d\n", (void *)&a, a);
    printf("x    is at %p and holds %.1f\n", (void *)&x, x);
    for (int i = 0; i < 3; i++) {
        printf("v[%d] is at %p and holds %d\n", i, (void *)&v[i], v[i]);
    }
    printf("p    is at %p and holds %p\n", (void *)&p, (void *)p);
    printf("*p   is %d\n", *p);
    return 0;
}
