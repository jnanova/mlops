/* nice.c: two children on processor 0, one with nice 0 and one with nice 5, count for one second */
#include <sched.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    volatile long *count = mmap(NULL, 2 * sizeof(long), PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
    int niceness[2] = {0, 5};
    pid_t pid[2];
    for (int i = 0; i < 2; i++) {
        pid[i] = fork();
        if (pid[i] == 0) {
            cpu_set_t one;
            CPU_ZERO(&one);
            CPU_SET(0, &one);
            sched_setaffinity(0, sizeof one, &one);   /* both on processor 0: they must share it */
            setpriority(PRIO_PROCESS, 0, niceness[i]);
            for (;;)
                count[i]++;                           /* counts in memory shared with the parent */
        }
    }
    sleep(1);
    kill(pid[0], SIGKILL), kill(pid[1], SIGKILL);
    waitpid(pid[0], NULL, 0), waitpid(pid[1], NULL, 0);
    printf("nice 0: %ld million counts\nnice 5: %ld million counts\nratio %.2f (the weights give 1024/335 = %.2f)\n",
           count[0] / 1000000, count[1] / 1000000, (double)count[0] / count[1], 1024.0 / 335);
    return 0;
}
