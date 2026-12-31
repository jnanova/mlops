/* binary8.c: the 8 bits of a number from 0 to 255. */
#include <stdio.h>

int main(void)
{
    int n;

    printf("A number from 0 to 255: ");
    scanf("%d", &n);
    /* TODO 4.3: compute the eight bits with / and % */
    int b7 = 0, b6 = 0, b5 = 0, b4 = 0, b3 = 0, b2 = 0, b1 = 0, b0 = n % 2;
    printf("%d = %d%d%d%d%d%d%d%d in binary, %02X in hexadecimal\n", n, b7, b6, b5, b4, b3, b2, b1, b0, n);
    return 0;
}
