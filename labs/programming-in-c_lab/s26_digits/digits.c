/* digits.c: recognises handwritten digits.    ./digits < ../data/digits.txt
 *
 * Every picture in the file is a line with the digit (its label) and 8 lines with 8 grey values from 0 to 16.
 */
#include <stdbool.h>
#include <stdio.h>
#include "weights.h"            /* the trained numbers BIAS[10] and WEIGHT[10][64] */

enum { PIXELS = 64, SHOWN = 3 };

/* Reads the next picture and its label. Returns false at the end of the input. */
bool read_digit(int x[PIXELS], int *label)
{
    if (scanf("%d", label) != 1) {      /* label is an address already: Session 28 */
        return false;
    }
    for (int p = 0; p < PIXELS; p++) {
        if (scanf("%d", &x[p]) != 1) {
            return false;
        }
    }
    return true;
}

/* Draws the picture with characters: the darker the ink, the denser the character. */
void print_picture(const int x[PIXELS])
{
    const char INK[] = " .:-=+*#@";     /* 9 characters for the grey values 0 to 16 */
    /* TODO 26.1: print INK[value / 2] twice for every pixel, and a new line after 8 pixels */
    (void)INK; (void)x;
}

/* The score of the digit d for the picture x: BIAS[d] plus the dot product of x with the 64 weights of d. */
int score(const int x[PIXELS], int d)
{
    /* TODO 26.2: the dot product of Session 20, with whole numbers */
    return -(x[0] + d + BIAS[0] + WEIGHT[0][0]);
}

/* The digit with the highest score. */
int recognise(const int x[PIXELS])
{
    /* TODO 26.3: compute the ten scores, and remember the best digit */
    return -x[0] - 1;
}

int main(void)
{
    int x[PIXELS], label;
    int n = 0, right = 0;
    int table[10][10] = {{0}};          /* table[a][b]: how many pictures of an a were taken for a b */

    while (read_digit(x, &label)) {
        n++;
        if (n <= SHOWN) {
            print_picture(x);
            printf("This is a %d; recognised as %d\n\n", label, recognise(x));
        }
        /* TODO 26.4: count the pictures that are recognised rightly, and fill the table */
    }
    printf("%d of %d pictures were recognised: %.1f %%\n\n", right, n, n > 0 ? 100.0 * right / n : 0.0);
    printf("        recognised as\n        ");
    for (int d = 0; d < 10; d++) {
        printf("%4d", d);
    }
    printf("\n");
    /* TODO 26.5: print the table; a dot for every 0 makes it easier to read */
    (void)table;
    return 0;
}
