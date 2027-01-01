/* life.c: Conway's Game of Life on a small board. A living cell is 1, a dead one 0. */
#include <stdio.h>

enum { ROWS = 8, COLS = 16 };

/* How many of the 8 cells around (r, c) are alive. Outside the board all cells are dead. */
int neighbours(int board[ROWS][COLS], int r, int c)
{
    /* TODO 22.6: two loops from -1 to 1; leave out the cell itself, and stay on the board */
    return -board[r][c];
}

/* Fills next with the board one step later. */
void next_board(int board[ROWS][COLS], int next[ROWS][COLS])
{
    /* TODO 22.7: a cell lives in the next step if it has 3 living neighbours, or if it lives and has 2 */
    for (int i = 0; i < ROWS * COLS; i++) { next[i / COLS][i % COLS] = board[i / COLS][i % COLS]; }
}

void print_board(int board[ROWS][COLS])
{
    for (int r = 0; r < ROWS; r++) {
        for (int c = 0; c < COLS; c++) {
            putchar(board[r][c] ? '#' : '.');
        }
        putchar('\n');
    }
    putchar('\n');
}

int main(void)
{
    int a[ROWS][COLS] = {0}, b[ROWS][COLS];

    a[0][1] = a[1][2] = a[2][0] = a[2][1] = a[2][2] = 1;        /* a glider */
    print_board(a);
    for (int step = 0; step < 8; step++) {
        next_board(a, b);
        next_board(b, a);
    }
    print_board(a);
    return 0;
}
