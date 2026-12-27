/* lost.c: two threads each add 1 a million times to one counter, with no lock */
#include <pthread.h>
#include <stdio.h>

#define EACH 1000000
static volatile long counter;           /* volatile: a load and a store every time, as with real work in the loop */

static void *add(void *arg) {
    (void)arg;
    for (int i = 0; i < EACH; i++)
        counter++;                      /* load, add 1, store: three steps, and the other thread runs between */
    return NULL;
}

int main(void) {
    for (int run = 1; run <= 3; run++) {
        pthread_t a, b;
        counter = 0;
        pthread_create(&a, NULL, add, NULL);
        pthread_create(&b, NULL, add, NULL);
        pthread_join(a, NULL);
        pthread_join(b, NULL);
        printf("run %d: %ld, not %d: %ld additions lost\n", run, counter, 2 * EACH, 2 * EACH - counter);
    }
    return 0;
}
