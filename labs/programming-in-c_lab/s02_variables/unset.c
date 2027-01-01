/* unset.c: a variable that was never given a value. */
#include <stdio.h>

int main(void)
{
    int marks1 = 71;
    int marks2 = 64;
    /* TODO 2.6: give total its first value */
    int total;

    total = total + marks1;
    total = total + marks2;
    printf("Total: %d\n", total);
    return 0;
}
