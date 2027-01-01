#include <stdbool.h>
#include "labtest.h"
typedef struct { int day; double tmax, tmin, rain; } Day;
bool save_days(const char name[], const Day d[], int n);
bool load_day(const char name[], int i, Day *d);

int main(void)
{
    const char name[] = "check_days.tmp";
    Day d[3] = {{1, 30, 20, 0}, {2, 31.5, 21, 4}, {3, 29, 19.5, 0}}, e = {0, 0, 0, 0};
    if (STEP("38.2", "save_days")) {
        CHECK(save_days(name, d, 3));
        FILE *f = fopen(name, "rb");
        CHECK(f != NULL);
        if (f != NULL) {
            fseek(f, 0, SEEK_END);
            CHECK_INT(ftell(f), 3 * sizeof(Day));
            fclose(f);
        }
        CHECK(!save_days("/no/such/folder/x", d, 3));
    }
    if (STEP("38.3", "load_day")) {
        FILE *f = fopen(name, "wb");
        if (f != NULL) {
            fwrite(d, sizeof d[0], 3, f);
            fclose(f);
        }
        CHECK(load_day(name, 1, &e));
        CHECK_INT(e.day, 2);
        CHECK_REAL(e.tmax, 31.5);
        CHECK(!load_day(name, 3, &e));
        CHECK(!load_day("/no/such/folder/x", 0, &e));
    }
    remove(name);
    return RESULT();
}
