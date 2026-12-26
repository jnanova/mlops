/* pool.c: a thread pool, and deadlock (see pool.h). */
#include "pool.h"
#include "labutil.h"
#include <errno.h>
#include <sched.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static void *worker(void *arg) {
    struct pool *p = arg;
    for (;;) {
        /* TODO 12.1: Wait for a task (or stop); take it off the queue; run it unlocked; then pending--, broadcast done at 0 */
        (void)p;
        TODO("12.1");
    }
}

int pool_init(struct pool *p, int nthreads) {
    memset(p, 0, sizeof *p);
    pthread_mutex_init(&p->lock, NULL);
    pthread_cond_init(&p->work, NULL);
    pthread_cond_init(&p->done, NULL);
    p->tids = malloc((size_t)nthreads * sizeof *p->tids);
    if (p->tids == NULL)
        return -1;
    for (int i = 0; i < nthreads; i++) {
        if (pthread_create(&p->tids[i], NULL, worker, p) != 0) {
            p->nthreads = i;                /* stop the threads started so far */
            pool_destroy(p);
            return -1;
        }
        p->nthreads = i + 1;
    }
    return 0;
}

void pool_destroy(struct pool *p) {
    pthread_mutex_lock(&p->lock);
    p->stop = 1;
    pthread_cond_broadcast(&p->work);
    pthread_mutex_unlock(&p->lock);
    for (int i = 0; i < p->nthreads; i++)
        pthread_join(p->tids[i], NULL);
    free(p->tids);
    pthread_mutex_destroy(&p->lock);
    pthread_cond_destroy(&p->work);
    pthread_cond_destroy(&p->done);
}

int pool_submit(struct pool *p, task_fn fn, void *arg) {
    struct task *t = malloc(sizeof *t);
    if (t == NULL)
        return -1;
    *t = (struct task){.fn = fn, .arg = arg, .next = NULL};
    /* TODO 12.2: Under the lock: add t at the tail (or as the head of an empty queue), pending++, signal work */
    free(t); (void)p;
    TODO("12.2");
    return 0;
}

void pool_wait(struct pool *p) {
    /* TODO 12.3: Under the lock, wait on done while pending is above 0 */
    (void)p;
    TODO("12.3");
}

struct rows_task {
    int n, lo, hi;
    const double *a, *b;
    double *c;
};

static void rows_ikj(void *arg) {       /* rows lo to hi-1 of c = a b, in the i, k, j order of Lab 9 */
    struct rows_task *t = arg;
    int n = t->n;
    for (int i = t->lo; i < t->hi; i++) {
        double *ci = &t->c[i * n];
        memset(ci, 0, (size_t)n * sizeof *ci);
        for (int k = 0; k < n; k++) {
            double r = t->a[i * n + k];
            for (int j = 0; j < n; j++)
                ci[j] += r * t->b[k * n + j];
        }
    }
}

void matmul_pool(struct pool *p, int n, const double *a, const double *b, double *c, int rows) {
    int ntasks = (n + rows - 1) / rows;
    struct rows_task *t = malloc((size_t)ntasks * sizeof *t);
    /* TODO 12.4: Task k does rows k*rows to min(n, (k+1)*rows) with rows_ikj; submit them all; wait; free t */
    (void)p; (void)a; (void)b; (void)c; (void)rows_ikj;
    TODO("12.4");
    free(t);
}

static void pause_us(long us) {         /* a little work while a lock is held: makes the deadlock likely */
    struct timespec d = {0, us * 1000};
    nanosleep(&d, NULL);
}

void transfer_naive(struct account *from, struct account *to, long amount) {
    pthread_mutex_lock(&from->lock);    /* thread 1: A then B; thread 2: B then A ... */
    pause_us(10);
    pthread_mutex_lock(&to->lock);      /* ... each holds one lock and waits for the other: for ever */
    from->balance -= amount;
    to->balance += amount;
    pthread_mutex_unlock(&to->lock);
    pthread_mutex_unlock(&from->lock);
}

void transfer_ordered(struct account *from, struct account *to, long amount) {
    if (from == to)
        return;
    /* TODO 12.5: Lock the account with the lower id first, then the other; move the money; unlock both */
    (void)amount; (void)pause_us;
    TODO("12.5");
}

long transfer_trylock(struct account *from, struct account *to, long amount) {
    if (from == to)
        return 0;
    long retries = 0;
    /* TODO 12.6: Loop: lock from; trylock to; if it is taken, unlock from, count a retry, sched_yield, try again */
    (void)from; (void)to; (void)amount;
    TODO("12.6");
    return retries;
}

/* The two kinds of per-thread counters: each thread adds 1 each times to its own counter. */
struct counting {
    long *v;
    long each;
};

static void *count_into(void *arg) {
    struct counting *c = arg;
    for (long i = 0; i < c->each; i++)  /* atomic, as a statistics counter that others may read would be: */
        __atomic_fetch_add(c->v, 1, __ATOMIC_RELAXED);  /* the core must own the cache line for each add */
    return NULL;
}

static long run_counts(long *slot[], int nthreads, long each) {
    pthread_t tid[64];
    struct counting c[64];
    for (int t = 0; t < nthreads; t++) {
        c[t] = (struct counting){.v = slot[t], .each = each};
        if (pthread_create(&tid[t], NULL, count_into, &c[t]) != 0)
            die("run_counts: pthread_create");
    }
    long total = 0;
    for (int t = 0; t < nthreads; t++) {
        pthread_join(tid[t], NULL);
        total += *slot[t];
    }
    return total;
}

long count_slots(struct slot *s, int nthreads, long each) {
    long *slot[64];
    for (int t = 0; t < nthreads; t++) {
        s[t].v = 0;
        slot[t] = &s[t].v;              /* 64 bytes apart (with step 12.7): one cache line each */
    }
    return run_counts(slot, nthreads, each);
}

long count_packed(long *v, int nthreads, long each) {
    long *slot[64];
    for (int t = 0; t < nthreads; t++) {
        v[t] = 0;
        slot[t] = &v[t];                /* 8 bytes apart: all on one cache line */
    }
    return run_counts(slot, nthreads, each);
}
