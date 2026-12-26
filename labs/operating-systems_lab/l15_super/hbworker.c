/* hbworker.c: a worker that prints a heartbeat at each step (given).
 *     ./hbworker NAME [--steps N] [--period MS] [--crash-at K] [--hang-at K] [--alloc MB] [--stubborn]
 * Prints "NAME step k" every MS milliseconds (default 50) for k = 1 to N (default 40), then exits with status 0.
 *   --crash-at K   aborts at step K (SIGABRT)          --hang-at K   stops at step K and never goes on
 *   --alloc MB     takes MB megabytes first; if it cannot, exits with status 4
 *   --stubborn     ignores SIGTERM; without it, SIGTERM makes it stop cleanly (status 0) at the next step
 * The crash and the hang happen only on the first run: a restarted worker (RESTARTS above 0 in its environment)
 * goes through, as a job that failed once for a passing reason would. */
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t stop = 0;
static void on_term(int sig) { (void)sig; stop = 1; }

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: hbworker NAME [--steps N] [--period MS] [--crash-at K] [--hang-at K] [--alloc MB]"
                        " [--stubborn]\n");
        return 1;
    }
    const char *name = argv[1];
    int steps = 40, period = 50, crash_at = -1, hang_at = -1, stubborn = 0;
    long alloc = 0;
    for (int i = 2; i < argc; i++) {
        if (strcmp(argv[i], "--stubborn") == 0)
            stubborn = 1;
        else if (i + 1 < argc && strcmp(argv[i], "--steps") == 0)
            steps = atoi(argv[++i]);
        else if (i + 1 < argc && strcmp(argv[i], "--period") == 0)
            period = atoi(argv[++i]);
        else if (i + 1 < argc && strcmp(argv[i], "--crash-at") == 0)
            crash_at = atoi(argv[++i]);
        else if (i + 1 < argc && strcmp(argv[i], "--hang-at") == 0)
            hang_at = atoi(argv[++i]);
        else if (i + 1 < argc && strcmp(argv[i], "--alloc") == 0)
            alloc = atol(argv[++i]);
    }
    const char *r = getenv("RESTARTS");
    int first_run = r == NULL || atoi(r) == 0;
    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_handler = stubborn ? SIG_IGN : on_term;
    sigaction(SIGTERM, &sa, NULL);
    if (alloc > 0) {
        char *p = malloc((size_t)alloc << 20);
        if (p == NULL) {
            fprintf(stderr, "%s: cannot take %ld MB: out of memory\n", name, alloc);
            return 4;
        }
        memset(p, 1, (size_t)alloc << 20);
    }
    const struct timespec tick = {period / 1000, (period % 1000) * 1000000L};
    for (int k = 1; k <= steps; k++) {
        nanosleep(&tick, NULL);
        if (stop) {
            printf("%s stopping cleanly at step %d\n", name, k);
            return 0;
        }
        if (first_run && k == crash_at)
            abort();
        if (first_run && k == hang_at)
            for (;;)
                pause();                /* alive, but no more heartbeats */
        printf("%s step %d\n", name, k);
        fflush(stdout);                 /* a pipe: without the flush the beat would wait in the buffer */
    }
    return 0;
}
