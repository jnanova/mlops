#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>

#define T 4
#define ITERS 1000000
/* shared and unprotected (volatile only stops GCC keeping it in a register) */
static volatile long plain;
static atomic_long counted;          /* shared, updated atomically */

static void *work(void *arg) {
    (void)arg;
    for (int i = 0; i < ITERS; i++) {
        /* a load, an add and a store: another thread can come in between */
        plain = plain + 1;
        atomic_fetch_add(&counted, 1);   /* one indivisible read-modify-write */
    }
    return NULL;
}

int main(void) {
    pthread_t th[T];
    for (int k = 0; k < T; k++)
        pthread_create(&th[k], NULL, work, NULL);
    for (int k = 0; k < T; k++)
        pthread_join(th[k], NULL);
    printf("expected %d\n", T * ITERS);
    printf("plain    %ld\n", plain);
    printf("atomic   %ld\n", atomic_load(&counted));
    return 0;
}
