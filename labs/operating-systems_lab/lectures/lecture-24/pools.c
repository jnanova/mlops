/* pools.c: ten million objects of 64 bytes, allocated and freed in batches of 1000, three ways */
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

enum { OBJ = 64, BATCH = 1000, ROUNDS = 10000 };

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static void *free_list;                 /* the pool: each free object holds the address of the next */
static void *pool_get(void) {
    void *p = free_list;
    free_list = *(void **)p;
    return p;
}
static void pool_put(void *p) {
    *(void **)p = free_list;
    free_list = p;
}

int main(void) {
    static void *obj[BATCH];
    volatile char sink = 0;
    double t0 = now();
    for (int r = 0; r < ROUNDS; r++) {
        for (int i = 0; i < BATCH; i++)
            obj[i] = malloc(OBJ), ((char *)obj[i])[0] = 1;
        for (int i = 0; i < BATCH; i++)
            sink += ((char *)obj[i])[0], free(obj[i]);
    }
    double t1 = now();
    char *slab = malloc((size_t)OBJ * BATCH);
    for (int i = 0; i < BATCH; i++)
        pool_put(slab + i * OBJ);
    for (int r = 0; r < ROUNDS; r++) {
        for (int i = 0; i < BATCH; i++)
            obj[i] = pool_get(), ((char *)obj[i])[0] = 1;
        for (int i = 0; i < BATCH; i++)
            sink += ((char *)obj[i])[0], pool_put(obj[i]);
    }
    double t2 = now();
    char *arena = malloc((size_t)OBJ * BATCH);
    for (int r = 0; r < ROUNDS; r++) {
        size_t top = 0;                 /* the arena is emptied at the start of each batch */
        for (int i = 0; i < BATCH; i++)
            obj[i] = arena + top, top += OBJ, ((char *)obj[i])[0] = 1;
        for (int i = 0; i < BATCH; i++)
            sink += ((char *)obj[i])[0];
    }
    double t3 = now();
    double n = (double)BATCH * ROUNDS;
    printf("malloc and free: %5.1f ns an object\npool:            %5.1f ns an object\narena:           %5.1f ns an object\n",
           (t1 - t0) / n * 1e9, (t2 - t1) / n * 1e9, (t3 - t2) / n * 1e9);
    free(slab), free(arena);
    return 0;
}
