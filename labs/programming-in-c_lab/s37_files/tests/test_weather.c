#include <stdbool.h>
#include "labtest.h"
typedef struct { int day; double tmax, tmin, rain; } Day;
bool parse_day(const char line[], Day *d);

int main(void)
{
    if (STEP("37.2", "parse_day")) {
        Day d = {0, 0, 0, 0};
        CHECK(parse_day("12,35.2,24.3,0.5\n", &d));
        CHECK_INT(d.day, 12);
        CHECK_REAL(d.tmax, 35.2);
        CHECK_REAL(d.tmin, 24.3);
        CHECK_REAL(d.rain, 0.5);
        CHECK(!parse_day("8,38.x,26.1,0.0\n", &d));
        CHECK(!parse_day("19,,27.0\n", &d));
        CHECK(!parse_day("\n", &d));
        CHECK(!parse_day("day,tmax,tmin,rain\n", &d));
    }
    return RESULT();
}
