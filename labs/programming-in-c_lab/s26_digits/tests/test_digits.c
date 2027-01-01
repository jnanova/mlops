#include "labtest.h"
enum { PIXELS = 64 };
int score(const int x[PIXELS], int d);
int recognise(const int x[PIXELS]);

/* the second and the third picture of data/digits.txt */
static const int NINE[PIXELS] = {
         0,  0,  9, 13,  7,  0,  0,  0,
         0,  0, 12, 16, 16,  2,  0,  0,
         0,  0, 12, 13, 16,  6,  0,  0,
         0,  0,  6, 16, 16, 14,  0,  0,
         0,  0,  0,  0,  2, 16,  3,  0,
         0,  0,  0,  0,  0,  9, 10,  0,
         0,  0,  3,  7, 12, 14, 16,  2,
         0,  0,  7, 12, 12, 12, 11,  0
    };
static const int SIX[PIXELS] = {
         0,  0,  0, 12, 13,  0,  0,  0,
         0,  0,  5, 16,  8,  0,  0,  0,
         0,  0, 13, 16,  3,  0,  0,  0,
         0,  0, 14, 13,  0,  0,  0,  0,
         0,  0, 15, 12,  7,  2,  0,  0,
         0,  0, 13, 16, 13, 16,  3,  0,
         0,  0,  7, 16, 11, 15,  8,  0,
         0,  0,  1,  9, 15, 11,  3,  0
    };

int main(void)
{
    const int zero[PIXELS] = {0};
    if (STEP("26.2", "score")) {
        CHECK_INT(score(zero, 0), 402);
        CHECK_INT(score(zero, 9), -866);
        CHECK_INT(score(NINE, 9), 2287);
        CHECK_INT(score(NINE, 3), 1157);
        CHECK_INT(score(SIX, 6), 3787);
    }
    if (STEP("26.3", "recognise")) {
        CHECK_INT(recognise(NINE), 9);
        CHECK_INT(recognise(SIX), 6);
    }
    return RESULT();
}
