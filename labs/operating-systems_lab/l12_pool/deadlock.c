/* deadlock.c: two threads, two accounts, opposite transfers (given; step 12.5 is the cure).
 *     ./deadlock          with transfer_naive: stops making progress, usually within a second
 *     ./deadlock ordered  with transfer_ordered: 2000 transfers each, done */
#include "pool.h"
#include "labutil.h"
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

static struct account a = {.id = 0, .balance = 1000, .lock = PTHREAD_MUTEX_INITIALIZER};
static struct account b = {.id = 1, .balance = 1000, .lock = PTHREAD_MUTEX_INITIALIZER};
static atomic_long done[2];
static int ordered;

static void *clerk(void *arg) {
    int me = arg != NULL;
    for (int i = 0; i < 2000; i++) {
        struct account *from = me ? &b : &a, *to = me ? &a : &b;    /* thread 0: a to b; thread 1: b to a */
        if (ordered)
            transfer_ordered(from, to, 1);
        else
            transfer_naive(from, to, 1);
        atomic_fetch_add(&done[me], 1);
    }
    return NULL;
}

int main(int argc, char **argv) {
    ordered = argc > 1 && strcmp(argv[1], "ordered") == 0;
    pthread_t t0, t1;
    if (pthread_create(&t0, NULL, clerk, NULL) != 0 || pthread_create(&t1, NULL, clerk, (void *)1) != 0)
        die("deadlock: pthread_create");
    long last = -1;
    for (;;) {                          /* a watchdog: is anyone getting anywhere? */
        usleep(500000);
        long now = atomic_load(&done[0]) + atomic_load(&done[1]);
        if (now == 4000) {
            pthread_join(t0, NULL);
            pthread_join(t1, NULL);
            printf("deadlock %s: all 4000 transfers done; balances %ld and %ld\n", ordered ? "ordered" : "naive",
                   a.balance, b.balance);
            return 0;
        }
        if (now == last) {
            printf("deadlock %s: no progress for half a second after %ld and %ld transfers.\n"
                   "  Thread 0 holds account a and waits for b; thread 1 holds b and waits for a.\n",
                   ordered ? "ordered" : "naive", atomic_load(&done[0]), atomic_load(&done[1]));
            fflush(stdout);             /* _exit does not flush: do it here */
            _exit(1);                   /* the threads can never be joined */
        }
        last = now;
    }
}
