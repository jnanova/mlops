/* limits.c: a child per limit: processor time, address space and descriptors */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

static void limit(int resource, rlim_t soft) {
    struct rlimit r;
    getrlimit(resource, &r);
    r.rlim_cur = soft;
    if (setrlimit(resource, &r) != 0)
        perror("setrlimit");
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    setrlimit(RLIMIT_CORE, &(struct rlimit){0, 0});
    int st;
    if (fork() == 0) {                  /* 1 second of processor time, then a loop that never ends */
        limit(RLIMIT_CPU, 1);
        for (volatile long i = 0;; i++)
            ;
    }
    wait(&st);
    printf("RLIMIT_CPU 1 s:     killed by signal %d (%s)\n", WTERMSIG(st), sigabbrev_np(WTERMSIG(st)));
    if (fork() == 0) {                  /* 256 MiB of address space, then malloc of 512 MiB */
        limit(RLIMIT_AS, 256 << 20);
        void *p = malloc(512 << 20);
        printf("RLIMIT_AS 256 MiB:  malloc(512 MiB) returned %s, errno %s\n", p ? "a block" : "NULL",
               strerrorname_np(errno));
        _exit(0);
    }
    wait(&st);
    if (fork() == 0) {                  /* 16 descriptors: 0, 1 and 2 are open, so 13 more */
        limit(RLIMIT_NOFILE, 16);
        int n = 0;
        while (open("/dev/null", O_RDONLY) >= 0)
            n++;
        printf("RLIMIT_NOFILE 16:   %d opens succeeded, then errno %s\n", n, strerrorname_np(errno));
        _exit(0);
    }
    wait(&st);
    return 0;
}
