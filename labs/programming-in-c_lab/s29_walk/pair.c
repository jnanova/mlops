/* pair.c: two pointers that move towards each other. */
#include <stdbool.h>
#include <stdio.h>

/* Turns the order of the n elements around. */
void reverse(int a[], int n)
{
    /* TODO 29.4: one pointer at the first element, one at the last */
    (void)a; (void)n;
}

/* Looks for two different elements with the sum total in an array in rising order. If there are such elements, their
 * addresses go to *first and *second, and the result is true. */
bool find_pair(const int a[], int n, int total, const int **first, const int **second)
{
    /* TODO 29.5: if the sum of the two ends is too small, move the left one; if it is too large, move the right one */
    (void)a; (void)n; (void)total; *first = *second = NULL; return false;
}

int main(void)
{
    int price[8] = {90, 75, 62, 48, 35, 30, 22, 10};
    const int *p, *q;

    reverse(price, 8);                  /* now in rising order */
    for (int total = 100; total <= 104; total++) {
        if (find_pair(price, 8, total, &p, &q)) {
            printf("%d = %d + %d, at the indexes %td and %td\n", total, *p, *q, p - price, q - price);
        } else {
            printf("%d: no pair\n", total);
        }
    }
    return 0;
}
