#include "labtest.h"
char *initials(const char s[]);

static void one(const char *s, const char *want)
{
    char *t = initials(s);
    CHECK_STR(t, want);
    free(t);
}

int main(void)
{
    if (STEP("44.2", "initials")) {
        one("asha", "A.");
        one("asha rani devi", "A. R. D.");
        one("  two   spaces ", "T. S.");
        one("a b c d e f", "A. B. C. D. E. F.");
        one("", "");
    }
    return RESULT();
}
