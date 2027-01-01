/* dangling.c: the function should return the address of the largest element, but it returns another address. */
#include <stdio.h>

int *largest(int a[], int n)
{
    /* TODO 27.5: read the warning of the compiler, and return the address of an element */
    int max = a[0];
    for (int i = 1; i < n; i++) {
        if (a[i] > max) {
            max = a[i];
        }
    }
    return &max;
}

int main(void)
{
    int a[5] = {3, 9, 4, 12, 7};
    int *p = largest(a, 5);

    printf("The largest is %d\n", *p);
    *p = 0;
    printf("Now the largest is %d\n", *largest(a, 5));
    return 0;
}
