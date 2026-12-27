/* steptime.c: where the time of a training step goes. Worker processes prepare batches (5 ms of work each)
 * and pass them through a ring in shared memory to a trainer whose step takes 2 ms; how long does the trainer
 * wait for data, with 1 to 4 workers? */
#include <semaphore.h>
#include <signal.h>
#include <stdio.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define CAP 8                           /* batches the ring holds */
#define STEPS 300                       /* training steps of each run */
struct batch {
    int id;
    float data[1024];
};
struct ring {
    sem_t slots, full, lock;
    int head, tail;
    struct batch b[CAP];
};

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static void work(double ms) {           /* stands for decoding, or for a step on the processor */
    double end = now() + ms / 1e3;
    while (now() < end)
        ;
}

static void worker(struct ring *r) {
    for (int id = 0;; id++) {
        struct batch b = {.id = id};
        work(5.0);                      /* read, decode and augment: 5 ms a batch */
        sem_wait(&r->slots);
        sem_wait(&r->lock);
        r->b[r->tail] = b;
        r->tail = (r->tail + 1) % CAP;
        sem_post(&r->lock);
        sem_post(&r->full);
    }
}

int main(void) {
    printf("%7s %10s %14s %14s\n", "workers", "steps/s", "trainer waits", "trainer works");
    for (int nw = 1; nw <= 4; nw++) {
        struct ring *r = mmap(NULL, sizeof *r, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0);
        sem_init(&r->slots, 1, CAP);
        sem_init(&r->full, 1, 0);
        sem_init(&r->lock, 1, 1);
        r->head = r->tail = 0;
        pid_t pid[4];
        for (int w = 0; w < nw; w++)
            if ((pid[w] = fork()) == 0)
                worker(r);
        double t0 = now(), waited = 0;
        for (int step = 0; step < STEPS; step++) {
            double w0 = now();
            sem_wait(&r->full);         /* the time spent here is time the trainer had no data */
            waited += now() - w0;
            sem_wait(&r->lock);
            struct batch b = r->b[r->head];
            r->head = (r->head + 1) % CAP;
            sem_post(&r->lock);
            sem_post(&r->slots);
            (void)b;
            work(2.0);                  /* the training step: 2 ms */
        }
        double total = now() - t0;
        for (int w = 0; w < nw; w++)    /* the run is over: stop the workers, then collect them */
            kill(pid[w], SIGTERM);
        while (wait(NULL) > 0)
            ;
        printf("%7d %10.0f %13.0f%% %13.0f%%\n", nw, STEPS / total, 100 * waited / total,
               100 * (total - waited) / total);
        munmap(r, sizeof *r);
    }
    return 0;
}
