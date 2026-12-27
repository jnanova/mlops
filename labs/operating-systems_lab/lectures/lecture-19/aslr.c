/* aslr.c: where the code, a global, the heap and the stack are, in this run */
#include <stdio.h>
#include <stdlib.h>

int global = 1;

int main(void) {
    int local = 2;
    void *heap = malloc(16);
    printf("main %p   global %p   heap %p   stack %p\n", (void *)main, (void *)&global, heap, (void *)&local);
    free(heap);
    return 0;
}
