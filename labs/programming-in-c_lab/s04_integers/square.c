/* square.c: the square of a whole number, also of a large one. */
#include <stdio.h>

int main(void)
{
    int n;

    printf("A whole number: ");
    scanf("%d", &n);
    /* TODO 4.5: multiply in a type that is large enough */
    long long square = n * n;
    printf("%d squared is %lld\n", n, square);
    return 0;
}
