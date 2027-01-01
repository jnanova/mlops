/* reverse.c: turns the order of an array around, in its own place. */
#include <stdio.h>

int main(void)
{
    enum { MAX = 1000 };
    int a[MAX];
    int n = 0;

    printf("Whole numbers, and Ctrl+D at the end:\n");
    while (n < MAX && scanf("%d", &a[n]) == 1) {
        n++;
    }
    /* TODO 19.3: exchange the first and the last, the second and the last but one, and so on */
    for (int i = 0; i < n; i++) {
        printf("%d ", a[i]);
    }
    printf("\n");
    return 0;
}
