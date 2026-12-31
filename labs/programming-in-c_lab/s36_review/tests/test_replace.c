#include "labtest.h"
char *replace(const char s[], char c, const char with[]);

static void one(const char *s, char c, const char *with, const char *want)
{
    char *t = replace(s, c, with);
    CHECK_STR(t, want);
    free(t);
}

int main(void)
{
    if (STEP("36.3", "replace")) {
        one("a-b-c", '-', "::", "a::b::c");
        one("a-b-c", '-', "", "abc");
        one("---", '-', "x", "xxx");
        one("abc", '-', "long", "abc");
        one("", '-', "long", "");
    }
    return RESULT();
}
