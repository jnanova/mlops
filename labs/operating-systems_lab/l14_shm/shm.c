/* shm.c: shared memory, and a data loader made of processes (see shm.h). */
#include "shm.h"
#include "labutil.h"
#include "product.h"
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include <signal.h>
#include <sys/mman.h>
#include <sys/prctl.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

struct ring *ring_create(int cap) {
    size_t bytes = sizeof(struct ring) + (size_t)cap * sizeof(struct batch);
    /* TODO 14.1: mmap bytes, shared and anonymous; sem_init slots (cap), full (0), mutex (1), all shared (pshared 1) */
    (void)bytes;
    TODO("14.1");
}

void ring_destroy(struct ring *r) {
    sem_destroy(&r->slots);
    sem_destroy(&r->full);
    sem_destroy(&r->mutex);
    munmap(r, r->bytes);
}

static void down(sem_t *s) {            /* sem_wait, again if a signal interrupts it */
    while (sem_wait(s) < 0 && errno == EINTR)
        ;
}

void ring_put(struct ring *r, const struct batch *b) {
    /* TODO 14.2: down(slots); down(mutex); copy b into r->b[tail]; move tail on; post mutex; post full */
    (void)r; (void)b; (void)down;
    TODO("14.2");
}

void ring_get(struct ring *r, struct batch *b) {
    /* TODO 14.3: down(full); down(mutex); copy r->b[head] out; move head on; post mutex; post slots */
    (void)r; (void)b;
    TODO("14.3");
}

/* 1 if the product has the four numbers, and they are plausible (energy at most 950 kcal, at most 100 g). */
static int usable(const struct product *p) {
    float e = p->nutr[N_ENERGY], f = p->nutr[N_FAT], c = p->nutr[N_CARBS], q = p->nutr[N_PROTEIN];
    return !isnan(e) && !isnan(f) && !isnan(c) && !isnan(q) && e > 0 && e <= 950 && f + c + q <= 100.5f;
}

void worker_main(struct ring *r, const char *path, int w, int nw, int epochs) {
    int fd = open(path, O_RDONLY);
    struct stat st;
    if (fd < 0 || fstat(fd, &st) < 0)
        die("worker %d: %s", w, path);
    const struct product *p = mmap(NULL, (size_t)st.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (p == MAP_FAILED)
        die("worker %d: mmap", w);
    long n = st.st_size / (long)sizeof *p, lo = w * n / nw, hi = (w + 1) * n / nw;
    struct batch b = {.n = 0};
    /* TODO 14.4: For each epoch, each usable product in [lo, hi): add it to b; put b when full. Then the rest; an n = 0 */
    (void)r; (void)w; (void)lo; (void)hi; (void)b; (void)epochs; (void)usable;
    TODO("14.4");
    munmap((void *)p, (size_t)st.st_size);
}

void train(struct ring *r, int nw, struct model *m) {
    memset(m, 0, sizeof *m);
    struct batch b;
    int finished = 0;
    const double lr = 0.5;              /* the inputs are scaled to 0..1 (grams / 100), the energy to /100 */
    /* TODO 14.5: Until nw empty batches: get one; the gradient of the mean squared error over it; w -= lr * gradient */
    (void)r; (void)nw; (void)b; (void)finished; (void)lr;
    TODO("14.5");
}

int load_and_train(const char *path, int nw, int cap, int epochs, struct model *m) {
    struct ring *r = ring_create(cap);
    if (r == NULL)
        return -1;
    pid_t pid[64];
    fflush(stdout);
    for (int w = 0; w < nw; w++) {
        pid[w] = fork();
        if (pid[w] == 0) {              /* the child shares the ring: it was mapped MAP_SHARED before fork */
            prctl(PR_SET_PDEATHSIG, SIGKILL);   /* if the trainer dies, so do its workers: none waits for ever */
            if (getppid() == 1)
                _exit(1);               /* the trainer died before prctl: too late to be told */
            worker_main(r, path, w, nw, epochs);
            _exit(0);
        }
    }
    train(r, nw, m);
    int bad = 0;
    for (int w = 0; w < nw; w++) {
        int st;
        waitpid(pid[w], &st, 0);
        bad |= !(WIFEXITED(st) && WEXITSTATUS(st) == 0);
    }
    ring_destroy(r);
    return bad ? -1 : 0;
}
