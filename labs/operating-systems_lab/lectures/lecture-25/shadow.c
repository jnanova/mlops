/* shadow.c: a block of 20 bytes, and a write one byte past its end */
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *p = malloc(20);
    memset(p, 'a', 20);
    p[20] = 'b';                        /* one byte too far: inside the red zone after the block */
    free(p);
    return 0;
}
