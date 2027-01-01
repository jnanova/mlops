/* isbn.c: the check digit of the number of a book. */
#include <stdbool.h>
#include <stdio.h>

/* true if n is a valid ISBN with 13 digits. From the right, the digits have the weights 1, 3, 1, 3, ...
 * The sum of the products must be divisible by 10. */
bool valid_isbn(long long n)
{
    /* TODO 18.1: take off one digit after the other; also the number of digits must be right */
    return n < 0;
}

int main(void)
{
    long long n;

    printf("ISBN without hyphens: ");
    scanf("%lld", &n);
    printf("%s\n", valid_isbn(n) ? "valid" : "not valid");
    return 0;
}
