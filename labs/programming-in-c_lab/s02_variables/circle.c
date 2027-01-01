/* circle.c: a named constant. */
#include <stdio.h>

int main(void)
{
    /* TODO 2.3: declare the constant PI */
    const double PI = 0;
    double radius = 2.5;

    printf("Radius:        %8.3f\n", radius);
    printf("Circumference: %8.3f\n", 2 * PI * radius);
    printf("Area:          %8.3f\n", PI * radius * radius);
    return 0;
}
