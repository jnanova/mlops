/* graceful.c: ten epochs of 0.1 s; SIGTERM stops it after the current epoch, with a checkpoint to resume from */
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t stop = 0;
static void on_term(int sig) { stop = sig; }

static int load(void) {                 /* the last epoch finished, from the checkpoint; 0 if none */
    int e = 0;
    FILE *f = fopen("ckpt.txt", "r");
    if (f) {
        if (fscanf(f, "%d", &e) != 1)
            e = 0;
        fclose(f);
    }
    return e;
}

static void save(int epoch) {           /* the atomic save of Lecture 9, in small */
    FILE *f = fopen("ckpt.txt.tmp", "w");
    fprintf(f, "%d\n", epoch);
    fflush(f);
    fsync(fileno(f));
    fclose(f);
    rename("ckpt.txt.tmp", "ckpt.txt");
}

int main(void) {
    struct sigaction sa = {0};
    sa.sa_handler = on_term;
    sigaction(SIGTERM, &sa, NULL);
    int start = load();
    printf("starting after epoch %d\n", start);
    for (int e = start + 1; e <= 10; e++) {
        struct timespec left = {0, 100000000};
        while (nanosleep(&left, &left) != 0)    /* an epoch of work: finish it even if a signal interrupts */
            ;
        save(e);
        if (stop) {
            printf("SIGTERM: stopped after epoch %d, checkpoint saved\n", e);
            fflush(stdout);
            return 75;                  /* EX_TEMPFAIL: stopped, can be resumed */
        }
    }
    printf("finished all 10 epochs\n");
    return 0;
}
