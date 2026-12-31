/* shadow.c: the sum of 1 to 5 should be 15, but this program prints 0. */
#include <stdio.h>

int main(void)
{
    int sum = 0;

    for (int i = 1; i <= 5; i++) {
        /* TODO 14.2: find out why the sum stays 0, and repair the line */
        int sum = 0;
        sum = sum + i;
    }
    printf("Sum: %d\n", sum);
    return 0;
}
