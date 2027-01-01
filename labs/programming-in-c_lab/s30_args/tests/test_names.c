#include "labtest.h"
int find_name(const char *const names[], int n, const char s[]);

int main(void)
{
    const char *const w[] = {"red", "green", "blue"};
    if (STEP("30.1", "find_name")) {
        char g[] = "green";
        CHECK_INT(find_name(w, 3, "red"), 0);
        CHECK_INT(find_name(w, 3, g), 1);
        CHECK_INT(find_name(w, 3, "blue"), 2);
        CHECK_INT(find_name(w, 3, "blu"), -1);
        CHECK_INT(find_name(w, 2, "blue"), -1);
    }
    return RESULT();
}
