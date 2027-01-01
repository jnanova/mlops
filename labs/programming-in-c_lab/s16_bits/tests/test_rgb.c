#include <stdint.h>
#include "labtest.h"
uint32_t pack(uint8_t red, uint8_t green, uint8_t blue);
uint8_t part(uint32_t colour, int shift);

int main(void)
{
    if (STEP("16.7", "pack")) {
        CHECK_INT(pack(0, 0, 0), 0);
        CHECK_INT(pack(0, 0, 9), 9);
        CHECK_INT(pack(1, 0, 0), 65536);
        CHECK_INT(pack(255, 128, 0), 0xFF8000);
        CHECK_INT(pack(255, 255, 255), 0xFFFFFF);
    }
    if (STEP("16.8", "part")) {
        CHECK_INT(part(0x123456, 16), 0x12);
        CHECK_INT(part(0x123456, 8), 0x34);
        CHECK_INT(part(0x123456, 0), 0x56);
    }
    return RESULT();
}
