/* point.c: a structure for a point in the plane. */
#include <math.h>
#include <stdio.h>

typedef struct {
    double x, y;
} Point;

/* The distance of two points. */
double distance(Point a, Point b)
{
    /* TODO 34.1: use the members a.x, a.y, b.x and b.y */
    (void)a; (void)b; return -1;
}

/* The point halfway between a and b. */
Point midpoint(Point a, Point b)
{
    /* TODO 34.2: fill a variable of the type Point, and return it */
    (void)b; return a;
}

int main(void)
{
    Point school = {1, 1}, well = {4, 5}, tree;

    tree = midpoint(school, well);
    printf("from the school to the well: %.2f km\n", distance(school, well));
    printf("the tree is at (%.1f, %.1f)\n", tree.x, tree.y);
    return 0;
}
