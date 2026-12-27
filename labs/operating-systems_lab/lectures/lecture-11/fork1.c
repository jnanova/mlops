/* fork1.c: one process calls fork, two processes return from it */
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    printf("before fork: pid %d\n", (int)getpid());
    fflush(stdout);                     /* why this matters: later in the lecture */
    pid_t pid = fork();
    if (pid < 0) {
        perror("fork");
        return 1;
    }
    if (pid == 0) {                     /* the child */
        printf("child:  pid %d, parent %d, fork returned %d\n", (int)getpid(), (int)getppid(), (int)pid);
        return 0;
    }
    waitpid(pid, NULL, 0);              /* the parent: wait for the child, so that its line comes first */
    printf("parent: pid %d, fork returned %d (the child's pid)\n", (int)getpid(), (int)pid);
    return 0;
}
