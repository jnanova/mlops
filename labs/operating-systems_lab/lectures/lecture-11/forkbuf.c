/* forkbuf.c: a printf without a newline before fork */
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    printf("A");                        /* stays in the stdio buffer: no newline, no flush */
    pid_t pid = fork();
    printf("B\n");
    if (pid > 0)
        waitpid(pid, NULL, 0);
    return 0;
}
