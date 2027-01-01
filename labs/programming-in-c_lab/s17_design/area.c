/* area.c: the area of a triangle from its three sides. The tests were written before the function. */
#include <assert.h>
#include <math.h>
#include <stdbool.h>
#include <stdio.h>

double triangle_area(double a, double b, double c);

/* true if x and y agree to 9 decimals. */
bool close_to(double x, double y)
{
    return fabs(x - y) < 1e-9;
}

/* Stops the program if the function gives a wrong answer. */
void test_triangle_area(void)
{
    assert(close_to(triangle_area(3, 4, 5), 6));
    assert(close_to(triangle_area(5, 4, 3), 6));
    assert(close_to(triangle_area(2, 2, 2), sqrt(3)));
    assert(close_to(triangle_area(13, 14, 15), 84));
}

int main(void)
{
    double a, b, c;

    test_triangle_area();
    printf("All tests passed\n");
    printf("Three sides: ");
    scanf("%lf %lf %lf", &a, &b, &c);
    printf("Area: %.4f\n", triangle_area(a, b, c));
    return 0;
}

/* Heron's formula. The three sides must form a triangle. */
double triangle_area(double a, double b, double c)
{
    /* TODO 17.8: first assert that the sides form a triangle; then use Heron's formula */
    return a + b + c;
}
