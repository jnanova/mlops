/* guard.c: a buffer of one page followed by a PROT_NONE page; a child writes past the end */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    char *p = mmap(NULL, 2 * 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    mprotect(p + 4096, 4096, PROT_NONE);            /* the second page: no access at all */
    pid_t pid = fork();
    if (pid == 0) {
        memset(p, 'x', 4096);                       /* fills the buffer: fine */
        printf("child: 4096 bytes written\n");
        fflush(stdout);
        p[4096] = 'y';                              /* one byte too far: into the guard page */
        printf("child: never printed\n");
        _exit(0);
    }
    int st;
    waitpid(pid, &st, 0);
    printf("parent: the child was killed by %s at the first byte past the buffer\n", sigabbrev_np(WTERMSIG(st)));
    return 0;
}
