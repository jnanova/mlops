/* perfect.c: this program should print the perfect numbers up to 10000: 6 28 496 8128. A number is perfect if it is
 * the sum of its divisors that are smaller than itself. There are three mistakes in its function. */
#include <stdio.h>

int sum_of_divisors(int n)
{
    /* TODO 18.4: find and repair the three mistakes in this function */
    int sum;
    for (int d = 1; d <= n; d++) {
        if (n / d == 0) {
            sum += d;
        }
    }
    return sum;
}

int main(void)
{
    for (int n = 2; n <= 10000; n++) {
        if (sum_of_divisors(n) == n) {
            printf("%d ", n);
        }
    }
    printf("\n");
    return 0;
}
