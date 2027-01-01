/* colour.c: three numbers from 0 to 255 as one colour. */
#include <stdio.h>

int main(void)
{
    int red, green, blue;

    printf("Red, green and blue, each from 0 to 255: ");
    scanf("%d %d %d", &red, &green, &blue);
    /* TODO 4.6: print the colour in hexadecimal and as one number */
    printf("%d %d %d\n", red, green, blue);
    return 0;
}
