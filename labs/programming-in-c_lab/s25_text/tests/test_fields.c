#include <stdbool.h>
#include "labtest.h"
bool get_field(const char line[], char sep, int k, char out[], int size);
bool is_whole_number(const char s[]);

int main(void)
{
    char f[6];
    if (STEP("25.3", "get_field")) {
        CHECK(get_field("ab,cde,f", ',', 0, f, 6));
        CHECK_STR(f, "ab");
        CHECK(get_field("ab,cde,f", ',', 1, f, 6));
        CHECK_STR(f, "cde");
        CHECK(get_field("ab,cde,f", ',', 2, f, 6));
        CHECK_STR(f, "f");
        CHECK(!get_field("ab,cde,f", ',', 3, f, 6));
        CHECK(get_field("a,,b,", ',', 1, f, 6));
        CHECK_STR(f, "");
        CHECK(get_field("a,,b,", ',', 3, f, 6));
        CHECK_STR(f, "");
        CHECK(!get_field("123456,x", ',', 0, f, 6));
        CHECK(get_field("a b", ' ', 1, f, 6));
        CHECK_STR(f, "b");
    }
    if (STEP("25.4", "is_whole_number")) {
        CHECK(is_whole_number("0"));
        CHECK(is_whole_number("-17"));
        CHECK(is_whole_number("+5"));
        CHECK(!is_whole_number(""));
        CHECK(!is_whole_number("-"));
        CHECK(!is_whole_number("38.x"));
        CHECK(!is_whole_number("3.5"));
        CHECK(!is_whole_number("12a"));
    }
    return RESULT();
}
