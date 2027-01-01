/* idx.c: shows one picture of a file in the form of the MNIST data.    ./idx ../data/digits.idx 7
 *
 * The file: four numbers of 4 bytes, the most significant byte first: 2051, the number of pictures, rows, columns;
 * then one byte for each pixel, picture by picture, row by row.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* Reads a number of 4 bytes whose first byte in the file is the largest one. Returns 0 at the end of the file. */
uint32_t read_u32(FILE *f)
{
    /* TODO 38.6: read the bytes one at a time, and put them together with shifts */
    (void)f; return 0;
}

int main(int argc, char *argv[])
{
    if (argc != 3) {
        fprintf(stderr, "usage: idx FILE NUMBER\n");
        return 1;
    }
    FILE *f = fopen(argv[1], "rb");
    long k = strtol(argv[2], NULL, 10);
    if (f == NULL || read_u32(f) != 2051) {
        fprintf(stderr, "idx: %s is not a file of pictures\n", argv[1]);
        if (f != NULL) {
            fclose(f);
        }
        return 1;
    }
    uint32_t n = read_u32(f), rows = read_u32(f), cols = read_u32(f);
    printf("%u pictures of %u x %u pixels\n", n, rows, cols);
    if (k >= 0 && k < n && fseek(f, 16 + k * rows * cols, SEEK_SET) == 0) {
        for (uint32_t i = 0; i < rows; i++) {
            for (uint32_t j = 0; j < cols; j++) {
                int v = getc(f);
                printf("%s", v > 10 ? "##" : v > 3 ? "++" : "..");
            }
            printf("\n");
        }
    }
    fclose(f);
    return 0;
}
