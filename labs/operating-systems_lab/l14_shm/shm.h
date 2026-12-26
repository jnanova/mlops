/* shm.h: shared memory, and a data loader made of processes (Lab 14).
 *
 * A training loop is fed by worker processes. They read products.bin, make batches of 64 products, and put them
 * into a ring of batches in shared memory; the trainer (the parent process) takes the batches out and fits
 *     energy (kcal per 100 g) = w0 fat + w1 carbohydrates + w2 protein      (grams per 100 g)
 * by stochastic gradient descent. The ring is guarded by three semaphores that live in the shared memory too.
 *
 *   ring_create(cap)            a ring of cap batches in memory shared with the children to come  (step 14.1)
 *   ring_put(r, b)              waits for a free slot; copies the batch in                        (step 14.2)
 *   ring_get(r, b)              waits for a batch; copies it out                                  (step 14.3)
 *   worker_main(r, path, w, nw, epochs)   worker w of nw: its share of the products, as batches,
 *                               epochs times; then one empty batch, to say it has finished        (step 14.4)
 *   train(r, nw, &m)            takes batches until nw empty ones have come; an SGD step on each  (step 14.5)
 *   load_and_train(path, nw, cap, epochs, &m)   forks the workers, trains, waits for them (given)
 */
#ifndef SHM_H
#define SHM_H
#include <semaphore.h>
#include <stddef.h>

#define BATCH 64

struct batch {
    int n;                      /* products in this batch; 0 means: this worker has finished */
    float x[BATCH][3];          /* fat, carbohydrates, protein */
    float y[BATCH];             /* energy */
};

struct ring {
    sem_t slots;                /* free slots */
    sem_t full;                 /* batches waiting */
    sem_t mutex;                /* a lock (a semaphore that starts at 1): guards head and tail */
    int cap, head, tail;
    size_t bytes;               /* the size of the mapping, for munmap */
    struct batch b[];           /* cap batches */
};

struct model {
    double w[3];
    long batches, samples;
    double loss[4096];          /* the mean squared error of every 10th batch, before its step */
    int nloss;
};

struct ring *ring_create(int cap);
void ring_destroy(struct ring *r);
void ring_put(struct ring *r, const struct batch *b);
void ring_get(struct ring *r, struct batch *b);
void worker_main(struct ring *r, const char *path, int w, int nw, int epochs);
void train(struct ring *r, int nw, struct model *m);
int load_and_train(const char *path, int nw, int cap, int epochs, struct model *m);
#endif
