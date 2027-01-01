/* picture.c: changes a grey picture in the PGM format.
 *
 *     ./picture negative < ../data/photo.pgm > negative.pgm
 *
 * The word after the program name chooses the filter: copy, negative, brighter, darker, threshold, blur, edges.
 */
#include <stdbool.h>
#include <stdio.h>
#include <string.h>

enum { MAX_ROWS = 600, MAX_COLS = 800 };

typedef unsigned char Pixel;                /* Pixel is now another name for this type: 0 is black, 255 is white */

/* static: such large arrays do not fit well on the stack */
static Pixel in[MAX_ROWS][MAX_COLS], out[MAX_ROWS][MAX_COLS];

/* Reads the pixels, row by row, from the standard input. */
bool read_pixels(Pixel p[MAX_ROWS][MAX_COLS], int rows, int cols)
{
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            if (scanf("%hhu", &p[r][c]) != 1) {
                return false;
            }
        }
    }
    return true;
}

/* Writes a picture in the PGM format to the standard output. */
void write_picture(Pixel p[MAX_ROWS][MAX_COLS], int rows, int cols)
{
    /* TODO 23.1: first the line P2, then "columns rows", then 255, then the pixels, one row on each line */
    (void)p; (void)rows; (void)cols;
}

/* Black becomes white, and white becomes black. */
void negative(Pixel a[MAX_ROWS][MAX_COLS], Pixel b[MAX_ROWS][MAX_COLS], int rows, int cols)
{
    /* TODO 23.2: the new value of every pixel is 255 minus the old one */
    (void)a; (void)b; (void)rows; (void)cols;
}

/* Adds change to every pixel. Results outside 0 to 255 become 0 or 255. */
void brighter(Pixel a[MAX_ROWS][MAX_COLS], Pixel b[MAX_ROWS][MAX_COLS], int rows, int cols, int change)
{
    /* TODO 23.3: compute in an int, and clamp the result before you store it */
    (void)a; (void)b; (void)rows; (void)cols; (void)change;
}

/* Only two values: white for pixels of at least level, black for the others. */
void threshold(Pixel a[MAX_ROWS][MAX_COLS], Pixel b[MAX_ROWS][MAX_COLS], int rows, int cols, int level)
{
    /* TODO 23.4: an expression with ? and : is enough */
    (void)a; (void)b; (void)rows; (void)cols; (void)level;
}

/* Every pixel becomes the mean of the 3 x 3 pixels around it. At the border only the pixels that exist count. */
void blur(Pixel a[MAX_ROWS][MAX_COLS], Pixel b[MAX_ROWS][MAX_COLS], int rows, int cols)
{
    /* TODO 23.5: for every pixel, add up the pixels around it and count them */
    (void)a; (void)b; (void)rows; (void)cols;
}

/* Bright where neighbouring pixels differ much, dark where they are alike. The border becomes black. */
void edges(Pixel a[MAX_ROWS][MAX_COLS], Pixel b[MAX_ROWS][MAX_COLS], int rows, int cols)
{
    /* TODO 23.6: (extension) |right - left| + |below - above|, at most 255 */
    (void)a; (void)b; (void)rows; (void)cols;
}

/* argv[1] is the first word after the name of the program (Session 30). */
int main(int argc, char *argv[])
{
    int rows, cols, max;
    const char *filter = argc > 1 ? argv[1] : "copy";

    if (scanf("P2 %d %d %d", &cols, &rows, &max) != 3 || rows > MAX_ROWS || cols > MAX_COLS || max != 255
            || !read_pixels(in, rows, cols)) {
        fprintf(stderr, "picture: this is not a picture I can read\n");
        return 1;
    }
    if (strcmp(filter, "copy") == 0) {
        write_picture(in, rows, cols);
        return 0;
    } else if (strcmp(filter, "negative") == 0) {
        negative(in, out, rows, cols);
    } else if (strcmp(filter, "brighter") == 0) {
        brighter(in, out, rows, cols, 60);
    } else if (strcmp(filter, "darker") == 0) {
        brighter(in, out, rows, cols, -60);
    } else if (strcmp(filter, "threshold") == 0) {
        threshold(in, out, rows, cols, 128);
    } else if (strcmp(filter, "blur") == 0) {
        blur(in, out, rows, cols);
    } else if (strcmp(filter, "edges") == 0) {
        edges(in, out, rows, cols);
    } else {
        fprintf(stderr, "picture: there is no filter %s\n", filter);
        return 1;
    }
    write_picture(out, rows, cols);
    return 0;
}
