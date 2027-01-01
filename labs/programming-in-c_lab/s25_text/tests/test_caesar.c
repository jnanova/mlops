#include "labtest.h"
void shift(char s[], int k);
int guess_shift(const char s[]);

int main(void)
{
    if (STEP("25.5", "shift")) {
        char a[] = "Hello, xyz!", b[] = "Zebra 9";
        shift(a, 3);
        CHECK_STR(a, "Khoor, abc!");
        shift(b, 0);
        CHECK_STR(b, "Zebra 9");
        shift(b, 25);
        CHECK_STR(b, "Ydaqz 9");
    }
    if (STEP("25.6", "guess_shift")) {
        CHECK_INT(guess_shift("eee"), 0);
        CHECK_INT(guess_shift("Phhw ph dw wkh juhhq wuhh"), 3);
        CHECK_INT(guess_shift("bbb"), 23);
    }
    return RESULT();
}
