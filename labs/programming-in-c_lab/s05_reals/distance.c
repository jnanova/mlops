/* distance.c: the distance between two points. */
#include <math.h>
#include <stdio.h>

int main(void)
{
    double x1, y1, x2, y2;

    printf("x and y of the two points: ");
    scanf("%lf %lf %lf %lf", &x1, &y1, &x2, &y2);
    /* TODO 5.3: compute the distance with sqrt */
    double distance = 0;
    printf("Distance: %.4f\n", distance);
    return 0;
}
