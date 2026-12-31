#include <stdbool.h>
#include "labtest.h"
bool is_palindrome(const char s[]);

int main(void)
{
    if (STEP("24.6", "is_palindrome")) {
        CHECK(is_palindrome("level"));
        CHECK(is_palindrome("Noon"));
        CHECK(is_palindrome("Was it a car or a cat I saw?"));
        CHECK(is_palindrome(""));
        CHECK(is_palindrome("a"));
        CHECK(is_palindrome("..."));
        CHECK(!is_palindrome("levels"));
        CHECK(!is_palindrome("ab"));
    }
    return RESULT();
}
