#include <stdbool.h>
#include "labtest.h"
bool parse_int(const char s[], int *value);

int main(void)
{
    if (STEP("28.5", "parse_int")) {
        int v = 5;
        CHECK(parse_int("42", &v));
        CHECK_INT(v, 42);
        CHECK(parse_int(" -7 \n", &v));
        CHECK_INT(v, -7);
        CHECK(!parse_int("", &v));
        CHECK(!parse_int("abc", &v));
        CHECK(!parse_int("12x", &v));
        CHECK(!parse_int("3.5", &v));
        CHECK_INT(v, -7);
    }
    return RESULT();
}
