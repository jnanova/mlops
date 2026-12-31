/* larger.c: first functions of your own. */
#include <stdio.h>

int larger(int a, int b);
int largest3(int a, int b, int c);

int main(void)
{
    int a, b, c;

    printf("Three whole numbers: ");
    scanf("%d %d %d", &a, &b, &c);
    printf("Larger of the first two: %d\n", larger(a, b));
    printf("Largest of all three: %d\n", largest3(a, b, c));
    return 0;
}

/* The larger of a and b. */
int larger(int a, int b)
{
    /* TODO 13.1: return the larger of a and b */
    return a + b;
}

/* The largest of a, b and c. */
int largest3(int a, int b, int c)
{
    /* TODO 13.2: use the function larger */
    return a + b + c;
}
