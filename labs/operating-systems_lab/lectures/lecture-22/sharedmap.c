/* sharedmap.c: a child writes into a shared and a private anonymous mapping; what does the parent see? */
#include <stdio.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int *shared = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    int *private = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    *shared = *private = 1;
    if (fork() == 0) {
        *shared = *private = 2;
        _exit(0);
    }
    wait(NULL);
    printf("after the child wrote 2: shared %d, private %d\n", *shared, *private);
    return 0;
}
