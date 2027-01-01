/* model.c: the weights of a small model in a binary file.
 *
 * The file: 4 characters "LIN1", the number n of weights as an int32_t, and n values of the type float.
 *     ./model save FILE       writes the weights of this program
 *     ./model load FILE       reads the file and prints the weights
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Writes the n weights to a new file. */
bool save_weights(const char name[], const float w[], int32_t n)
{
    /* TODO 38.4: three calls of fwrite; the result is right only if each one wrote everything */
    (void)name; (void)w; (void)n; return false;
}

/* Reads the weights into new memory and stores their number in *n. Returns NULL if the file does not exist, does not
 * begin with "LIN1", or is too short. The caller must free the result. */
float *load_weights(const char name[], int32_t *n)
{
    /* TODO 38.5: test everything that comes from the file before you use it */
    (void)name; *n = 0; return NULL;
}

int main(int argc, char *argv[])
{
    const float w[5] = {0.5f, -1.25f, 2, 0, 1024};

    if (argc != 3 || (strcmp(argv[1], "save") != 0 && strcmp(argv[1], "load") != 0)) {
        fprintf(stderr, "usage: model save FILE   or   model load FILE\n");
        return 1;
    }
    if (strcmp(argv[1], "save") == 0) {
        if (!save_weights(argv[2], w, 5)) {
            fprintf(stderr, "model: cannot write %s\n", argv[2]);
            return 1;
        }
    } else {
        int32_t n;
        float *v = load_weights(argv[2], &n);
        if (v == NULL) {
            fprintf(stderr, "model: %s is not a file of weights\n", argv[2]);
            return 1;
        }
        for (int i = 0; i < n; i++) {
            printf("w[%d] = %g\n", i, v[i]);
        }
        free(v);
    }
    return 0;
}
