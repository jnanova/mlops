/* shapes.c: an enumeration says which kind of shape is stored, and a union holds its sizes. */
#include <math.h>
#include <stdio.h>

enum Kind { CIRCLE, RECTANGLE, TRIANGLE };

typedef struct {
    enum Kind kind;
    union {
        double radius;                          /* CIRCLE */
        struct { double width, height; } rect;  /* RECTANGLE */
        struct { double a, b, c; } side;        /* TRIANGLE */
    } u;
} Shape;

/* The area of the shape. */
double area(const Shape *s)
{
    /* TODO 35.1: a switch on s->kind; for a triangle, p = (a + b + c) / 2 and the area sqrt(p(p - a)(p - b)(p - c)) */
    (void)s; return -1;
}

int main(void)
{
    const char *const name[] = {"circle", "rectangle", "triangle"};
    Shape shape[3] = {
        {CIRCLE, {.radius = 1}},
        {RECTANGLE, {.rect = {3, 2.5}}},
        {TRIANGLE, {.side = {3, 4, 5}}}
    };

    for (int i = 0; i < 3; i++) {
        printf("%-10s %.4f\n", name[shape[i].kind], area(&shape[i]));
    }
    printf("%zu bytes for each shape\n", sizeof(Shape));
    return 0;
}
