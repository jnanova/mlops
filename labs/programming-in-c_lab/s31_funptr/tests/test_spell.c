#include <stdbool.h>
#include "labtest.h"
int compare_text(const void *p, const void *q);
bool is_known(const char word[]);
extern const char *known[];

int main(void)
{
    const char *a = "rain", *b = "river", *c = "rain ";
    if (STEP("31.7", "compare_text")) {
        CHECK(compare_text(&a, &b) < 0);
        CHECK(compare_text(&b, &a) > 0);
        CHECK(compare_text(&a, &c) < 0);
        CHECK_INT(compare_text(&a, &a), 0);
    }
    if (STEP("31.8", "is_known")) {
        qsort(known, 24, sizeof known[0], compare_text);
        CHECK(is_known("rain"));
        CHECK(is_known("a"));
        CHECK(is_known("well"));
        CHECK(!is_known("rane"));
        CHECK(!is_known(""));
    }
    return RESULT();
}
