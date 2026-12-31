#include <stdint.h>
#include "labtest.h"
int dot(uint32_t a, uint32_t b);

int main(void)
{
    if (STEP("16.9", "dot")) {
        CHECK_INT(dot(0, 0), 32);
        CHECK_INT(dot(0, 0xFFFFFFFF), -32);
        CHECK_INT(dot(0, 0x0000FFFF), 0);
        CHECK_INT(dot(5, 4), 30);
    }
    return RESULT();
}
