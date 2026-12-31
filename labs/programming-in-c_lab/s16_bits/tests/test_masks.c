#include <stdbool.h>
#include <stdint.h>
#include "labtest.h"
uint32_t set_bit(uint32_t x, int k);
uint32_t clear_bit(uint32_t x, int k);
bool test_bit(uint32_t x, int k);
int count_ones(uint32_t x);

int main(void)
{
    if (STEP("16.2", "set_bit")) {
        CHECK_INT(set_bit(0, 0), 1);
        CHECK_INT(set_bit(8, 1), 10);
        CHECK_INT(set_bit(10, 3), 10);
        CHECK_INT(set_bit(0, 31), 2147483648LL);
    }
    if (STEP("16.3", "clear_bit")) {
        CHECK_INT(clear_bit(10, 1), 8);
        CHECK_INT(clear_bit(10, 0), 10);
        CHECK_INT(clear_bit(0xFFFFFFFF, 31), 0x7FFFFFFF);
    }
    if (STEP("16.4", "test_bit")) {
        CHECK(test_bit(10, 1));
        CHECK(!test_bit(10, 2));
        CHECK(test_bit(0x80000000, 31));
    }
    if (STEP("16.5", "count_ones")) {
        CHECK_INT(count_ones(0), 0);
        CHECK_INT(count_ones(1), 1);
        CHECK_INT(count_ones(255), 8);
        CHECK_INT(count_ones(0x80000001), 2);
        CHECK_INT(count_ones(0xFFFFFFFF), 32);
    }
    return RESULT();
}
