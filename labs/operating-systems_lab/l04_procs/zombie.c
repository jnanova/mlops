/* zombie.c: a child that has ended but has not been waited for (given; no steps).
 *     ./zombie &  then, within two seconds,  ps -o pid,ppid,stat,comm --ppid $!
 * shows the child with state Z (a zombie) until the parent waits for it. */
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    pid_t pid = fork();
    if (pid == 0)
        _exit(0);                       /* the child ends at once */
    printf("zombie: child %d has ended; waiting 2 s before waiting for it\n", (int)pid);
    fflush(stdout);
    sleep(2);
    int status;
    waitpid(pid, &status, 0);
    printf("zombie: child %d reaped\n", (int)pid);
    return 0;
}
