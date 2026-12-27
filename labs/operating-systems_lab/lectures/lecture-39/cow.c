/* cow.c: after fork, a private mapping is copied when written; a shared one is the same memory in both */
#include <stdio.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int *priv = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    int *shared = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    if (priv == MAP_FAILED || shared == MAP_FAILED) {
        perror("mmap");
        return 1;
    }
    *priv = *shared = 1;
    if (fork() == 0) {
        *priv = *shared = 42;           /* the child writes both */
        _exit(0);
    }
    wait(NULL);
    printf("after the child wrote 42: private %d, shared %d\n", *priv, *shared);
    return 0;
}
