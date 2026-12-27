/* aslr.c: where the code, the heap, a library and the stack are, in this run */
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int local;
    void *heap = malloc(16);
    printf("code %p  heap %p  libc %p  stack %p\n", (void *)main, heap, (void *)printf, (void *)&local);
    free(heap);
    return 0;
}
