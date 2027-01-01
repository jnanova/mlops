#include "labtest.h"
enum { ROWS = 8, COLS = 16 };
int neighbours(int board[ROWS][COLS], int r, int c);
void next_board(int board[ROWS][COLS], int next[ROWS][COLS]);

int main(void)
{
    int a[ROWS][COLS] = {0}, b[ROWS][COLS] = {0};
    a[0][0] = a[0][1] = a[1][1] = a[7][15] = 1;
    if (STEP("22.6", "neighbours")) {
        CHECK_INT(neighbours(a, 0, 0), 2);
        CHECK_INT(neighbours(a, 1, 0), 3);
        CHECK_INT(neighbours(a, 1, 1), 2);
        CHECK_INT(neighbours(a, 7, 15), 0);
        CHECK_INT(neighbours(a, 6, 14), 1);
    }
    if (STEP("22.7", "next_board")) {
        next_board(a, b);
        CHECK_INT(b[0][0], 1);
        CHECK_INT(b[1][0], 1);
        CHECK_INT(b[1][1], 1);
        CHECK_INT(b[7][15], 0);
        CHECK_INT(b[2][2], 0);
    }
    return RESULT();
}
