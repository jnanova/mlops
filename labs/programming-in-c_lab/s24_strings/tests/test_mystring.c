#include <stdbool.h>
#include "labtest.h"
int length(const char s[]);
bool equal(const char a[], const char b[]);
bool copy(char to[], int size, const char from[]);
bool append(char to[], int size, const char from[]);

int main(void)
{
    char t[6];
    if (STEP("24.1", "length")) {
        CHECK_INT(length(""), 0);
        CHECK_INT(length("a"), 1);
        CHECK_INT(length("two words"), 9);
    }
    if (STEP("24.2", "equal")) {
        CHECK(equal("", ""));
        CHECK(equal("tree", "tree"));
        CHECK(!equal("tree", "tref"));
        CHECK(!equal("tree", "trees"));
        CHECK(!equal("trees", "tree"));
        CHECK(!equal("", "a"));
    }
    if (STEP("24.3", "copy")) {
        CHECK(copy(t, 6, "abc"));
        CHECK_STR(t, "abc");
        CHECK(copy(t, 6, "abcde"));
        CHECK_STR(t, "abcde");
        CHECK(!copy(t, 6, "abcdef"));
        CHECK_STR(t, "abcde");
        CHECK(copy(t, 6, ""));
        CHECK_STR(t, "");
    }
    if (STEP("24.4", "append")) {
        strcpy(t, "ab");
        CHECK(append(t, 6, "cd"));
        CHECK_STR(t, "abcd");
        CHECK(append(t, 6, ""));
        CHECK_STR(t, "abcd");
        CHECK(!append(t, 6, "xyz"));
        CHECK_STR(t, "abcdx");
    }
    return RESULT();
}
