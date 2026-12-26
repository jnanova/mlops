#include <stdio.h>

/* 8 floats in one 256-bit value (GCC and Clang) */
typedef float v8f __attribute__((vector_size(32)));

int main(void) {
    v8f a = {1, 2, 3, 4, 5, 6, 7, 8};
    v8f b = {10, 20, 30, 40, 50, 60, 70, 80};
    /* element by element, in all 8 lanes at once */
    v8f c = a * b + a;
    for (int i = 0; i < 8; i++)
        printf(i ? " %g" : "%g", c[i]);
    printf("\n%zu bytes, %zu lanes\n", sizeof c, sizeof c / sizeof c[0]);
    return 0;
}
