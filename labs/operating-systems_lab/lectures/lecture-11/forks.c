/* forks.c: three forks in a loop; how many lines are printed? */
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    for (int i = 0; i < 3; i++)
        fork();
    printf("hello from %d\n", (int)getpid());
    while (wait(NULL) > 0)              /* each process waits for its own children */
        ;
    return 0;
}
