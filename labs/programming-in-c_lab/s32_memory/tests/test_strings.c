#include "labtest.h"
char *copy_string(const char s[]);
char *join(const char a[], const char b[]);

int main(void)
{
    if (STEP("32.1", "copy_string")) {
        char a[] = "Asha";
        char *t = copy_string(a);
        CHECK(t != NULL && t != a);
        CHECK_STR(t, "Asha");
        a[0] = 'X';
        CHECK_STR(t, "Asha");
        free(t);
        t = copy_string("");
        CHECK_STR(t, "");
        free(t);
    }
    if (STEP("32.2", "join")) {
        char *t = join("one", "two");
        CHECK_STR(t, "onetwo");
        free(t);
        t = join("", "x");
        CHECK_STR(t, "x");
        free(t);
    }
    return RESULT();
}
