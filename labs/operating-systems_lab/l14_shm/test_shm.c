/* test_shm.c: the tests of Lab 14 (steps 14.1 to 14.5), in order. A watchdog stops a test that hangs. */
#include "shm.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>
#include "labtest.h"

static void on_alarm(int sig) {
    (void)sig;
    static const char msg[] = "test_shm: no progress for 60 s: a process waits on a semaphore for ever\n";
    if (write(2, msg, sizeof msg - 1) < 0)
        _exit(2);
    _exit(1);
}

static pid_t fork_child(void) {         /* a child that dies with the test: it never waits for ever alone */
    pid_t pid = fork();
    if (pid == 0)
        prctl(PR_SET_PDEATHSIG, SIGKILL);
    return pid;
}

static int value(sem_t *s) {
    int v;
    sem_getvalue(s, &v);
    return v;
}

static void test_create(void) {
    SECTION("14.1 ring_create");
    struct ring *r = ring_create(4);
    CHECK(r != NULL);
    if (r == NULL)
        return;
    CHECK(value(&r->slots) == 4 && value(&r->full) == 0 && value(&r->mutex) == 1);
    CHECK(r->cap == 4 && r->head == 0 && r->tail == 0);
    pid_t pid = fork_child();
    if (pid == 0) {
        r->head = 77;                   /* written by the child ... */
        _exit(0);
    }
    waitpid(pid, NULL, 0);
    CHECK_INT(r->head, 77);             /* ... seen by the parent: the memory is shared, not copied */
    r->head = 0;
    ring_destroy(r);
}

static void test_put(void) {
    SECTION("14.2 ring_put");
    struct ring *r = ring_create(4);
    struct batch b = {0};
    for (int i = 1; i <= 3; i++) {
        b.n = i;
        b.y[0] = (float)(10 * i);
        ring_put(r, &b);
    }
    CHECK(value(&r->slots) == 1 && value(&r->full) == 3 && value(&r->mutex) == 1);
    CHECK_INT(r->tail, 3);
    CHECK(r->b[1].n == 2 && r->b[2].y[0] == 30);
    ring_destroy(r);
}

static void test_get(void) {
    SECTION("14.3 ring_get");
    struct ring *r = ring_create(4);
    struct batch b = {0};
    pid_t pid = fork_child();           /* a child puts 1000 batches through a ring of 4 */
    if (pid == 0) {
        for (int i = 0; i < 1000; i++) {
            b.n = i % BATCH + 1;
            b.y[0] = (float)i;
            ring_put(r, &b);
        }
        _exit(0);
    }
    int in_order = 1;
    for (int i = 0; i < 1000; i++) {
        ring_get(r, &b);
        in_order &= b.n == i % BATCH + 1 && b.y[0] == (float)i;
    }
    waitpid(pid, NULL, 0);
    CHECK(in_order);
    CHECK(value(&r->slots) == 4 && value(&r->full) == 0);
    ring_destroy(r);
}

static void drain(struct ring *r, long *batches, long *samples, int *ends) {
    struct batch b;
    while (value(&r->full) > 0) {
        ring_get(r, &b);
        if (b.n == 0)
            (*ends)++;
        else {
            (*batches)++;
            *samples += b.n;
        }
    }
}

static void test_worker(void) {
    SECTION("14.4 worker_main");
    struct ring *r = ring_create(512);  /* big enough to take everything: no one needs to wait */
    long batches = 0, samples = 0;
    int ends = 0;
    worker_main(r, "../data/products.bin", 0, 1, 1);
    drain(r, &batches, &samples, &ends);
    CHECK_INT(samples, 10444);          /* every usable product, once */
    CHECK_INT(batches, (10444 + BATCH - 1) / BATCH);
    CHECK_INT(ends, 1);
    samples = 0;
    ends = 0;
    for (int w = 0; w < 3; w++) {       /* three workers share the table out */
        worker_main(r, "../data/products.bin", w, 3, 2);
        drain(r, &batches, &samples, &ends);
    }
    CHECK_INT(samples, 2 * 10444);      /* two epochs */
    CHECK_INT(ends, 3);
    ring_destroy(r);
}

static void test_train(void) {
    SECTION("14.5 train");
    static struct model m;
    CHECK_INT(load_and_train("../data/products.bin", 3, 8, 10, &m), 0);
    CHECK_INT(m.samples, 10 * 10444);
    printf("train: energy = %.2f fat + %.2f carbohydrates + %.2f protein (least squares: 8.96, 3.96, 4.00)\n",
           m.w[0], m.w[1], m.w[2]);
    CHECK_NEAR(m.w[0], 8.96, 0.4);      /* Atwater's factors are 9, 4 and 4 */
    CHECK_NEAR(m.w[1], 3.96, 0.4);
    CHECK_NEAR(m.w[2], 4.00, 0.4);
    CHECK(m.nloss > 10 && m.loss[m.nloss - 1] < m.loss[0] / 10);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    signal(SIGALRM, on_alarm);
    alarm(60);
    test_create();
    test_put();
    test_get();
    test_worker();
    test_train();
    return report("test_shm");
}
