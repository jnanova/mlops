/* lockorder.c: two code paths take the same two locks in opposite orders; this run does not deadlock */
#include <pthread.h>
#include <stdio.h>

static pthread_mutex_t model = PTHREAD_MUTEX_INITIALIZER, stats = PTHREAD_MUTEX_INITIALIZER;
static long updates, reads;

static void *trainer(void *arg) {       /* updates the model, then the statistics */
    pthread_mutex_lock(&model);
    pthread_mutex_lock(&stats);
    updates++;
    pthread_mutex_unlock(&stats);
    pthread_mutex_unlock(&model);
    return arg;
}

static void *reporter(void *arg) {      /* reads the statistics, then the model: the opposite order */
    pthread_mutex_lock(&stats);
    pthread_mutex_lock(&model);
    reads++;
    pthread_mutex_unlock(&model);
    pthread_mutex_unlock(&stats);
    return arg;
}

int main(void) {
    pthread_t t;
    pthread_create(&t, NULL, trainer, NULL);
    pthread_join(t, NULL);              /* the two threads never overlap in this program... */
    pthread_create(&t, NULL, reporter, NULL);
    pthread_join(t, NULL);              /* ...so it cannot deadlock; run together, they could */
    printf("%ld update, %ld read: no deadlock this time\n", updates, reads);
    return 0;
}
