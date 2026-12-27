/* cow.c: after fork, parent and child have the same addresses but separate memory */
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>

int counter = 1;                        /* a global */

int main(void) {
    int *heap = malloc(sizeof *heap);
    *heap = 100;
    pid_t pid = fork();
    if (pid == 0) {
        counter = 2;
        *heap = 200;
        printf("child:  counter = %d at %p, *heap = %d at %p\n", counter, (void *)&counter, *heap, (void *)heap);
        return 0;
    }
    waitpid(pid, NULL, 0);
    printf("parent: counter = %d at %p, *heap = %d at %p\n", counter, (void *)&counter, *heap, (void *)heap);
    free(heap);
    return 0;
}
