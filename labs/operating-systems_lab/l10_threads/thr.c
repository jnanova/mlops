/* thr.c: threads (see thr.h). */
#include "thr.h"
#include "labutil.h"
#include "product.h"
#include <math.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <string.h>

static const int FEATURES[D] = {N_ENERGY, N_FAT, N_SATFAT, N_CARBS, N_SUGARS, N_PROTEIN, N_SALT};

int load_dataset(const char *path, struct dataset *ds) {
    size_t n;
    struct product *p = prod_load(path, &n);
    if (p == NULL)
        return -1;
    ds->x = malloc(n * D * sizeof *ds->x);
    ds->grade = malloc(n);
    ds->n = 0;
    for (size_t i = 0; i < n; i++) {
        int ok = p[i].nutriscore >= 'a' && p[i].nutriscore <= 'e';
        for (int f = 0; f < D; f++)
            ok &= !isnan(p[i].nutr[FEATURES[f]]);
        if (!ok)
            continue;
        for (int f = 0; f < D; f++)
            ds->x[ds->n * D + f] = p[i].nutr[FEATURES[f]];
        ds->grade[ds->n++] = p[i].nutriscore;
    }
    for (int f = 0; f < D; f++) {       /* standardise each column: mean 0, standard deviation 1 */
        double s = 0, ss = 0;
        for (int i = 0; i < ds->n; i++)
            s += ds->x[i * D + f];
        double mean = s / ds->n;
        for (int i = 0; i < ds->n; i++)
            ss += (ds->x[i * D + f] - mean) * (ds->x[i * D + f] - mean);
        double sd = sqrt(ss / ds->n);
        for (int i = 0; i < ds->n; i++)
            ds->x[i * D + f] = (float)((ds->x[i * D + f] - mean) / sd);
    }
    free(p);
    return 0;
}

void free_dataset(struct dataset *ds) {
    free(ds->x);
    free(ds->grade);
}

static float dist2(const float *a, const float *b) {
    float s = 0;
    for (int f = 0; f < D; f++)
        s += (a[f] - b[f]) * (a[f] - b[f]);
    return s;
}

#define KMAX 32

char knn_predict(const struct dataset *ds, int i, int k) {
    float best_d[KMAX];                 /* the k nearest so far, nearest first: m of them */
    int best_j[KMAX] = {0}, m = 0;
    if (k > KMAX)
        k = KMAX;
    /* TODO 10.1: Keep the k nearest rows j != i in best_d/best_j by insertion; then vote (ties: the nearest wins) */
    (void)ds; (void)i; (void)k; (void)best_d; (void)best_j; (void)m; (void)dist2;
    TODO("10.1");
}

long knn_rows(const struct dataset *ds, int lo, int hi, int k) {
    long right = 0;
    for (int i = lo; i < hi; i++)
        right += knn_predict(ds, i, k) == ds->grade[i];
    return right;
}

struct slice {                          /* what one thread is given, and what it gives back */
    const struct dataset *ds;
    int lo, hi, k;
    long right;
};

static void *knn_worker(void *arg) {
    struct slice *s = arg;
    s->right = knn_rows(s->ds, s->lo, s->hi, s->k);
    return NULL;
}

long knn_parallel(const struct dataset *ds, int k, int nthreads) {
    pthread_t tid[64];
    struct slice sl[64];
    long total = 0;
    /* TODO 10.2: Give thread t the rows t*n/T to (t+1)*n/T; create the threads; join them all; add up their counts */
    (void)ds; (void)k; (void)nthreads; (void)tid; (void)sl; (void)knn_worker;
    TODO("10.2");
    return total;
}

/* The counters. Each runs nthreads threads of one worker function, each adding 1 "each" times. */
static long counter;
static atomic_long acounter;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static long each_n;

static long run_threads(void *(*worker)(void *), int nthreads, long each) {
    pthread_t tid[64];
    counter = 0;
    atomic_store(&acounter, 0);
    each_n = each;
    for (int t = 0; t < nthreads; t++)
        if (pthread_create(&tid[t], NULL, worker, NULL) != 0)
            die("run_threads: pthread_create");
    for (int t = 0; t < nthreads; t++)
        pthread_join(tid[t], NULL);
    return counter + atomic_load(&acounter);
}

static void *racy_worker(void *arg) {
    (void)arg;
    volatile long *c = &counter;        /* volatile: a load and a store every time, as in a loop with real work */
    for (long i = 0; i < each_n; i++)
        (*c)++;                         /* load, add, store: another thread may store in between */
    return NULL;
}

long count_racy(int nthreads, long each) {
    return run_threads(racy_worker, nthreads, each);
}

static void *mutex_worker(void *arg) {
    (void)arg;
    /* TODO 10.3: Each addition between pthread_mutex_lock and pthread_mutex_unlock of the one lock */
    (void)lock;
    TODO("10.3");
    return NULL;
}

long count_mutex(int nthreads, long each) {
    return run_threads(mutex_worker, nthreads, each);
}

static void *local_worker(void *arg) {
    (void)arg;
    /* TODO 10.4: Count in a local variable (no sharing at all); at the end add it to counter once, under the lock */
    TODO("10.4");
    return NULL;
}

long count_local(int nthreads, long each) {
    return run_threads(local_worker, nthreads, each);
}

static void *atomic_worker(void *arg) {
    (void)arg;
    /* TODO 10.5: Each addition an atomic_fetch_add on acounter: one indivisible read-modify-write */
    TODO("10.5");
    return NULL;
}

long count_atomic(int nthreads, long each) {
    return run_threads(atomic_worker, nthreads, each);
}
