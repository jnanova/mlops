#include <stdbool.h>
#include "labtest.h"
bool valid_isbn(long long n);

int main(void)
{
    if (STEP("18.1", "valid_isbn")) {
        CHECK(valid_isbn(9780131103627LL));
        CHECK(valid_isbn(9780393979503LL));
        CHECK(!valid_isbn(9780131103628LL));
        CHECK(!valid_isbn(9780131130627LL));
        CHECK(!valid_isbn(10));
        CHECK(!valid_isbn(0));
    }
    return RESULT();
}
