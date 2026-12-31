/* fraction.c: exact arithmetic with fractions. */
#include <stdio.h>

typedef struct {
    int num, den;               /* always in lowest terms, and den > 0 */
} Fraction;

/* The greatest common divisor of two numbers that are not negative. */
int gcd(int a, int b)
{
    while (b != 0) {
        int r = a % b;
        a = b;
        b = r;
    }
    return a;
}

/* The fraction num / den in lowest terms, for den != 0. */
Fraction make_fraction(int num, int den)
{
    /* TODO 34.3: move a minus sign to the numerator, then divide both by their greatest common divisor */
    Fraction f = {den, num}; return f;
}

Fraction add(Fraction a, Fraction b)
{
    /* TODO 34.4: a.num / a.den + b.num / b.den with a common denominator; let make_fraction do the rest */
    (void)b; return a;
}

int main(void)
{
    Fraction sum = {0, 1};

    for (int k = 1; k <= 10; k++) {
        sum = add(sum, make_fraction(1, k));
    }
    printf("1 + 1/2 + ... + 1/10 = %d/%d\n", sum.num, sum.den);

    Fraction third = add(make_fraction(1, 2), make_fraction(-1, 6));
    printf("1/2 - 1/6 = %d/%d\n", third.num, third.den);
    return 0;
}
