/* withdraw.c: two threads take 100 from an account that holds 100; every access is under the mutex */
#include <pthread.h>
#include <stdio.h>

#define ROUNDS 20000
static pthread_mutex_t m = PTHREAD_MUTEX_INITIALIZER;
static long balance;                    /* guarded by m */
static pthread_barrier_t go, done;

static long get_balance(void) {
    pthread_mutex_lock(&m);
    long b = balance;
    pthread_mutex_unlock(&m);
    return b;
}

static void take(long amount) {
    pthread_mutex_lock(&m);
    balance -= amount;
    pthread_mutex_unlock(&m);
}

static void approve(void) {             /* the bank's checks of the request: about a microsecond */
    for (volatile int i = 0; i < 300; i++)
        ;
}

static void *customer(void *arg) {
    for (int r = 0; r < ROUNDS; r++) {
        pthread_barrier_wait(&go);      /* both customers start together */
        if (get_balance() >= 100) {     /* check ... */
            approve();
            take(100);                  /* ... then act: two critical sections, not one */
        }
        pthread_barrier_wait(&done);
    }
    return arg;
}

int main(void) {
    pthread_t t[2];
    long overdrawn = 0;
    pthread_barrier_init(&go, NULL, 3);
    pthread_barrier_init(&done, NULL, 3);
    for (int i = 0; i < 2; i++)
        pthread_create(&t[i], NULL, customer, NULL);
    for (int r = 0; r < ROUNDS; r++) {
        balance = 100;                  /* no customer runs between the barriers: no lock needed */
        pthread_barrier_wait(&go);
        pthread_barrier_wait(&done);
        overdrawn += balance < 0;
    }
    for (int i = 0; i < 2; i++)
        pthread_join(t[i], NULL);
    printf("the account was overdrawn in %ld of %d rounds\n", overdrawn, ROUNDS);
    return 0;
}
