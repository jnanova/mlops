/* order.c: a worker uses the settings that main fills in after starting it; it works, and it is wrong */
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

struct settings {
    int batch;
    double rate;
};
static struct settings *cfg;            /* set by main, read by the worker: nothing orders the two */

static void *worker(void *arg) {
    usleep(100000);                     /* the worker happens to start slowly... */
    printf("worker: batch %d, rate %.2f\n", cfg->batch, cfg->rate);   /* ...so cfg is set by now */
    return arg;
}

int main(void) {
    static struct settings s = {64, 0.01};
    pthread_t t;
    pthread_create(&t, NULL, worker, NULL);
    cfg = &s;                           /* the bug: this belongs before pthread_create */
    pthread_join(t, NULL);
    return 0;
}
