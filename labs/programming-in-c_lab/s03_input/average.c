/* average.c: the average of two whole numbers. */
#include <stdio.h>

int main(void)
{
    int a, b;

    printf("Two whole numbers: ");
    scanf("%d %d", &a, &b);
    /* TODO 3.2: compute the average as a real number */
    double average = (a + b) / 2;
    printf("The average is %.1f\n", average);
    return 0;
}
