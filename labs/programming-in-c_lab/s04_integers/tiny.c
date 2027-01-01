/* tiny.c: the same eight bits read with and without a sign. */
#include <stdint.h>
#include <stdio.h>

int main(void)
{
    int n;

    printf("A whole number: ");
    scanf("%d", &n);
    /* TODO 4.7: store n in 8 bits, with and without a sign */
    uint8_t without_sign = 0;
    int8_t with_sign = 0;
    printf("uint8_t: %d\n", without_sign);
    printf("int8_t:  %d\n", with_sign);
    return 0;
}
