/* pending.c: SIGINT blocked, sent, held pending, then delivered when unblocked */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static volatile sig_atomic_t got = 0;
static void on_int(int sig) { (void)sig; got++; }

static void show(const char *when) {
    char line[128];
    FILE *f = fopen("/proc/self/status", "r");
    while (fgets(line, sizeof line, f))
        if (strncmp(line, "ShdPnd:", 7) == 0 || strncmp(line, "SigBlk:", 7) == 0)
            printf("%-18s %s", when, line);
    fclose(f);
}

int main(void) {
    struct sigaction sa = {0};
    sa.sa_handler = on_int;
    sigaction(SIGINT, &sa, NULL);
    sigset_t s, old;
    sigemptyset(&s);
    sigaddset(&s, SIGINT);
    sigprocmask(SIG_BLOCK, &s, &old);
    show("blocked:");
    kill(getpid(), SIGINT);             /* sent while blocked: held */
    kill(getpid(), SIGINT);             /* a second one: merged with the first */
    sigset_t p;
    sigpending(&p);
    printf("after two kills: SIGINT pending = %d, handler ran %d times\n", sigismember(&p, SIGINT), (int)got);
    show("still blocked:");
    sigprocmask(SIG_SETMASK, &old, NULL);   /* unblock: the pending SIGINT is delivered now, once */
    printf("after unblocking: handler ran %d time(s)\n", (int)got);
    show("unblocked:");
    return 0;
}
