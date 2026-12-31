/* marks.c: the marks of a class. How many are above the mean? */
#include <stdio.h>

int main(void)
{
    enum { MAX = 100 };
    double mark[MAX];
    int n = 0;
    double sum = 0;
    int above = 0;

    printf("Marks, and Ctrl+D at the end:\n");
    /* TODO 19.1: read at most MAX marks into the array, and count them in n */
    /* TODO 19.2: first the sum, then a second loop that counts the marks above the mean */
    (void)mark;
    printf("%d marks, mean %.2f, above the mean: %d\n", n, n > 0 ? sum / n : 0.0, above);
    return 0;
}
