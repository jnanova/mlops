#include <pthread.h>
#include <stdio.h>

#define N (1 << 24)                 /* 16 Mi ints, 64 MiB */
#define T 4                         /* threads */
static int a[N];

/* the work of one thread, and its result */
struct part { long lo, hi; long long sum; };

static void *sum_part(void *arg) {
    struct part *p = arg;
    long long s = 0;                /* a private accumulator, in a register */
    for (long i = p->lo; i < p->hi; i++)
        s += a[i];
    p->sum = s;                     /* one write, at the end */
    return NULL;
}

int main(void) {
    for (long i = 0; i < N; i++)
        a[i] = i % 10;
    pthread_t th[T];
    struct part parts[T];
    /* start T threads, each on a quarter of the array */
    for (int k = 0; k < T; k++) {
        parts[k] = (struct part){(long)N * k / T, (long)N * (k + 1) / T, 0};
        pthread_create(&th[k], NULL, sum_part, &parts[k]);
    }
    long long total = 0;
    for (int k = 0; k < T; k++) {   /* wait for each thread, then add its result */
        pthread_join(th[k], NULL);
        total += parts[k].sum;
        printf("thread %d: elements %ld to %ld, sum %lld\n", k, parts[k].lo,
               parts[k].hi - 1, parts[k].sum);
    }
    long long check = 0;
    for (long i = 0; i < N; i++)
        check += a[i];
    printf("total %lld, serial sum %lld\n", total, check);
    return 0;
}
