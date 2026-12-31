#include "labtest.h"
typedef struct { double x, y; } Point;
double distance(Point a, Point b);
Point midpoint(Point a, Point b);

int main(void)
{
    Point a = {0, 0}, b = {3, -4}, c = {-1, -1};
    if (STEP("34.1", "distance")) {
        CHECK_REAL(distance(a, b), 5);
        CHECK_REAL(distance(b, a), 5);
        CHECK_REAL(distance(b, c), 5);
        CHECK_REAL(distance(c, c), 0);
    }
    if (STEP("34.2", "midpoint")) {
        Point m = midpoint(b, c);
        CHECK_REAL(m.x, 1);
        CHECK_REAL(m.y, -2.5);
        CHECK_REAL(b.x, 3);
    }
    return RESULT();
}
