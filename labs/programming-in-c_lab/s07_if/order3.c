/* order3.c: puts three numbers in order. */
#include <stdio.h>

int main(void)
{
    int a, b, c, t;

    printf("Three whole numbers: ");
    scanf("%d %d %d", &a, &b, &c);
    /* TODO 7.5: exchange values until a <= b <= c */
    t = a;
    a = t;
    printf("%d %d %d\n", a, b, c);
    return 0;
}
