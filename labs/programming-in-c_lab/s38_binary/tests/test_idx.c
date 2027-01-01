#include <stdint.h>
#include "labtest.h"
uint32_t read_u32(FILE *f);

int main(void)
{
    if (STEP("38.6", "read_u32")) {
        const unsigned char b[] = {0, 0, 8, 3, 1, 2, 3, 4, 255, 255, 255, 254, 7};
        FILE *f = tmpfile();
        CHECK(f != NULL);
        if (f != NULL) {
            fwrite(b, 1, sizeof b, f);
            rewind(f);
            CHECK_INT(read_u32(f), 2051);
            CHECK_INT(read_u32(f), 0x01020304);
            CHECK_INT(read_u32(f), 4294967294u);
            CHECK_INT(read_u32(f), 0);
            fclose(f);
        }
    }
    return RESULT();
}
