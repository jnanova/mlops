/* pool.h: a thread pool, and deadlock (Lab 12).
 *
 * A thread pool starts its threads once; then any number of tasks (a function and its argument) are submitted
 * to a queue, and the threads take them off it, one at a time, and run them.
 *
 *   pool_init(p, n), pool_destroy(p)    starts n threads; stops them after the queue is empty (given)
 *   worker(p)                  the loop of each thread: take a task, run it, report it done           (step 12.1)
 *   pool_submit(p, fn, arg)    adds a task to the end of the queue and wakes a thread                 (step 12.2)
 *   pool_wait(p)               waits until every task submitted so far has finished                   (step 12.3)
 *   matmul_pool(p, n, a, b, c, rows)    c = a b, as tasks of rows rows each                           (step 12.4)
 *   transfer_ordered(from, to, amount)  moves money between accounts without deadlock: locks in order  (step 12.5)
 *   transfer_trylock(from, to, amount)  the same by backing off when the second lock is taken         (step 12.6)
 *   struct slot                one counter for each thread, each on a cache line of its own          (step 12.7)
 */
#ifndef POOL_H
#define POOL_H
#include <pthread.h>
#include <stdalign.h>

typedef void (*task_fn)(void *arg);

struct task {
    task_fn fn;
    void *arg;
    struct task *next;
};

struct pool {
    pthread_t *tids;
    int nthreads;
    struct task *head, *tail;   /* the queue: take at head, add at tail */
    int pending;                /* tasks submitted and not yet finished (queued or running) */
    int stop;                   /* set by pool_destroy: the threads end when the queue is empty */
    pthread_mutex_t lock;
    pthread_cond_t work;        /* signalled when a task is queued, or stop is set */
    pthread_cond_t done;        /* broadcast when pending falls to 0 */
};

int pool_init(struct pool *p, int nthreads);
void pool_destroy(struct pool *p);
int pool_submit(struct pool *p, task_fn fn, void *arg);
void pool_wait(struct pool *p);
void matmul_pool(struct pool *p, int n, const double *a, const double *b, double *c, int rows);

struct account {
    int id;                     /* the order in which locks are taken: lower id first */
    long balance;
    pthread_mutex_t lock;
};
void transfer_naive(struct account *from, struct account *to, long amount);
void transfer_ordered(struct account *from, struct account *to, long amount);
long transfer_trylock(struct account *from, struct account *to, long amount);   /* returns the retries */

/* TODO 12.7: Pad the counter so that each struct slot fills (and is aligned to) a cache line of 64 bytes */
struct slot {
    long v;
};
long count_slots(struct slot *s, int nthreads, long each);
long count_packed(long *v, int nthreads, long each);
#endif
