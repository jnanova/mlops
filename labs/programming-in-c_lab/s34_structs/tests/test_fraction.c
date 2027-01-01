#include "labtest.h"
typedef struct { int num, den; } Fraction;
Fraction make_fraction(int num, int den);
Fraction add(Fraction a, Fraction b);

static int is(Fraction f, int num, int den) { return f.num == num && f.den == den; }

int main(void)
{
    if (STEP("34.3", "make_fraction")) {
        CHECK(is(make_fraction(6, 8), 3, 4));
        CHECK(is(make_fraction(6, -8), -3, 4));
        CHECK(is(make_fraction(-6, -8), 3, 4));
        CHECK(is(make_fraction(0, 5), 0, 1));
        CHECK(is(make_fraction(7, 1), 7, 1));
    }
    if (STEP("34.4", "add")) {
        Fraction a = {1, 2}, b = {1, 3}, c = {-1, 2};
        CHECK(is(add(a, b), 5, 6));
        CHECK(is(add(a, a), 1, 1));
        CHECK(is(add(a, c), 0, 1));
    }
    return RESULT();
}
