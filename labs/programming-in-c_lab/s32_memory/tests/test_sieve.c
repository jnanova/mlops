#include <stdbool.h>
#include "labtest.h"
bool *sieve(int n);

int main(void)
{
    if (STEP("32.6", "sieve")) {
        bool *out = sieve(100);
        CHECK(out != NULL);
        if (out != NULL) {
            CHECK(out[0] && out[1] && !out[2] && !out[3] && out[4]);
            CHECK(!out[97] && out[91] && out[99] && out[100]);
        }
        free(out);
        out = sieve(49);
        CHECK(out != NULL && out[49] && !out[47]);
        free(out);
        out = sieve(1);
        CHECK(out != NULL && out[0] && out[1]);
        free(out);
    }
    return RESULT();
}
