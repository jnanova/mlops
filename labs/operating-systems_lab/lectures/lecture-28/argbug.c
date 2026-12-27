/* argbug.c: passing the address of the loop variable to each thread, and what goes wrong */
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

static void *show(void *arg) {
    usleep(10000);                      /* by the time the thread looks, the loop has moved on */
    printf("a thread was given %d\n", *(int *)arg);
    return NULL;
}

int main(void) {
    pthread_t tid[4];
    int i, ids[4];
    for (i = 0; i < 4; i++)
        pthread_create(&tid[i], NULL, show, &i);        /* wrong: all four get the same address */
    for (int k = 0; k < 4; k++)
        pthread_join(tid[k], NULL);
    for (i = 0; i < 4; i++) {
        ids[i] = i;                                     /* right: each its own element, which outlives it */
        pthread_create(&tid[i], NULL, show, &ids[i]);
        usleep(20000);                                  /* (only to print in order) */
    }
    for (int k = 0; k < 4; k++)
        pthread_join(tid[k], NULL);
    return 0;
}
