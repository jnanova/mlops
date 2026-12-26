/* test_pool.c: the tests of Lab 12 (steps 12.1 to 12.7), in order. A watchdog stops a test that hangs. */
#include "pool.h"
#include "labutil.h"
#include <signal.h>
#include <stdatomic.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "labtest.h"

static void on_alarm(int sig) {
    (void)sig;
    static const char msg[] = "test_pool: no progress for 60 s: threads wait for ever (a deadlock, or a lost wake-up)\n";
    if (write(2, msg, sizeof msg - 1) < 0)
        _exit(2);
    _exit(1);
}

static atomic_int done_count;
static void count_task(void *arg) {
    (void)arg;
    atomic_fetch_add(&done_count, 1);
}
static void slow_task(void *arg) {
    usleep((useconds_t)(intptr_t)arg);
    atomic_fetch_add(&done_count, 1);
}

static int wait_until(int want, double secs) {      /* polls done_count, for the tests before pool_wait */
    double end = now_sec() + secs;
    while (atomic_load(&done_count) < want && now_sec() < end)
        usleep(1000);
    return atomic_load(&done_count);
}

static void test_worker(void) {
    SECTION("12.1 worker");
    struct pool p;
    pool_init(&p, 2);
    atomic_store(&done_count, 0);
    struct task *t = malloc(sizeof *t);         /* a task queued by hand, as pool_submit will do */
    *t = (struct task){.fn = count_task};
    pthread_mutex_lock(&p.lock);
    p.head = p.tail = t;
    p.pending = 1;
    pthread_cond_signal(&p.work);
    pthread_mutex_unlock(&p.lock);
    CHECK_INT(wait_until(1, 5.0), 1);
    usleep(20000);
    pthread_mutex_lock(&p.lock);
    CHECK_INT(p.pending, 0);
    CHECK(p.head == NULL && p.tail == NULL);
    pthread_mutex_unlock(&p.lock);
    pool_destroy(&p);                           /* the threads see stop and an empty queue, and end */
    CHECK(1);
}

static void test_submit(void) {
    SECTION("12.2 pool_submit");
    struct pool p;
    pool_init(&p, 4);
    atomic_store(&done_count, 0);
    int bad = 0;
    for (int i = 0; i < 1000; i++)
        bad += pool_submit(&p, count_task, NULL) != 0;
    CHECK_INT(bad, 0);
    CHECK_INT(wait_until(1000, 10.0), 1000);
    pool_destroy(&p);
}

static void test_wait(void) {
    SECTION("12.3 pool_wait");
    struct pool p;
    pool_init(&p, 4);
    pool_wait(&p);                              /* nothing submitted: returns at once */
    atomic_store(&done_count, 0);
    for (int i = 0; i < 200; i++)
        pool_submit(&p, slow_task, (void *)(intptr_t)(i % 7 * 100));
    pool_wait(&p);
    CHECK_INT(atomic_load(&done_count), 200);   /* every task has finished when pool_wait returns */
    for (int i = 0; i < 50; i++)
        pool_submit(&p, slow_task, (void *)(intptr_t)500);
    pool_wait(&p);
    CHECK_INT(atomic_load(&done_count), 250);
    pool_destroy(&p);
}

static void test_matmul(void) {
    SECTION("12.4 matmul_pool");
    struct pool p;
    pool_init(&p, 3);
    int sizes[][2] = {{100, 7}, {64, 64}, {50, 1}, {33, 100}};
    for (int s = 0; s < 4; s++) {
        int n = sizes[s][0];
        double *a = malloc((size_t)n * n * sizeof *a), *b = malloc((size_t)n * n * sizeof *b),
               *c = malloc((size_t)n * n * sizeof *c), *d = malloc((size_t)n * n * sizeof *d);
        for (int i = 0; i < n * n; i++) {
            a[i] = (i * 7 % 11) - 5;
            b[i] = (i * 3 % 13) - 6;
            c[i] = 1e9;
        }
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) {
                double t = 0;
                for (int k = 0; k < n; k++)
                    t += a[i * n + k] * b[k * n + j];
                d[i * n + j] = t;
            }
        matmul_pool(&p, n, a, b, c, sizes[s][1]);
        CHECK(memcmp(c, d, (size_t)n * n * sizeof *c) == 0);   /* whole numbers: exactly equal */
        free(a); free(b); free(c); free(d);
    }
    pool_destroy(&p);
}

static struct account acc[5];
static int use_trylock;
static atomic_long retries;

static void *bank_clerk(void *arg) {
    unsigned seed = (unsigned)(intptr_t)arg;
    for (int i = 0; i < 1500; i++) {
        int f = rand_r(&seed) % 5, t = rand_r(&seed) % 5;
        if (use_trylock)
            atomic_fetch_add(&retries, transfer_trylock(&acc[f], &acc[t], 1 + rand_r(&seed) % 100));
        else
            transfer_ordered(&acc[f], &acc[t], 1 + rand_r(&seed) % 100);
    }
    return NULL;
}

static long run_bank(int trylock) {
    for (int i = 0; i < 5; i++) {
        acc[i].id = i;
        acc[i].balance = 1000;
        pthread_mutex_init(&acc[i].lock, NULL);
    }
    use_trylock = trylock;
    pthread_t tid[4];
    for (int t = 0; t < 4; t++)
        pthread_create(&tid[t], NULL, bank_clerk, (void *)(intptr_t)(t + 1));
    for (int t = 0; t < 4; t++)
        pthread_join(tid[t], NULL);
    long total = 0;
    for (int i = 0; i < 5; i++)
        total += acc[i].balance;
    return total;
}

static void test_ordered(void) {
    SECTION("12.5 transfer_ordered");
    CHECK_INT(run_bank(0), 5000);               /* finishes (no deadlock), and no money is made or lost */
}

static void test_trylock(void) {
    SECTION("12.6 transfer_trylock");
    CHECK_INT(run_bank(1), 5000);
    printf("transfer_trylock: %ld retries in 6000 transfers\n", atomic_load(&retries));
}

static void test_slot(void) {
    SECTION("12.7 struct slot");
    CHECK_INT(sizeof(struct slot), 64);
    CHECK_INT(_Alignof(struct slot), 64);
    static struct slot s[4];
    CHECK_INT(count_slots(s, 4, 100000), 400000);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    signal(SIGALRM, on_alarm);
    alarm(60);
    test_worker();
    test_submit();
    test_wait();
    test_matmul();
    test_ordered();
    test_trylock();
    test_slot();
    return report("test_pool");
}
