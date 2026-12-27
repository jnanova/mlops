/* share.c: what threads share (globals, the heap) and what each has of its own (its stack) */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int global;                             /* one copy, seen by every thread */
int *heap;                              /* a block from malloc: also one copy */

struct result {
    int id, saw_global;
    uintptr_t local_at;                 /* the address of the thread's local variable, as a number */
};

static void *worker(void *arg) {
    struct result *r = arg;
    int local = 100 * (r->id + 1);      /* on this thread's own stack */
    r->local_at = (uintptr_t)&local;
    r->saw_global = global;
    heap[r->id] = local;                /* each thread writes its own element of the shared block */
    return NULL;
}

int main(void) {
    pthread_t tid[3];
    struct result res[3];
    heap = calloc(3, sizeof *heap);
    global = 42;
    for (int i = 0; i < 3; i++) {
        res[i].id = i;
        pthread_create(&tid[i], NULL, worker, &res[i]);
    }
    for (int i = 0; i < 3; i++)
        pthread_join(tid[i], NULL);
    for (int i = 0; i < 3; i++)
        printf("thread %d: saw global = %d; wrote heap[%d] = %d; its local was at %#lx\n", i, res[i].saw_global, i,
               heap[i], (unsigned long)res[i].local_at);
    printf("main:     its local is at %p\n", (void *)&tid);
    free(heap);
    return 0;
}
