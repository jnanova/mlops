/* partial.c: four threads count the values of a quarter of an array each, keeping their counts in three ways */
#include <pthread.h>
#include <stdalign.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define N (1L << 26)                    /* 64 million small numbers, 0 to 3, one byte each */
#define T 4
static unsigned char *a;
static long packed[T][4];               /* 32 bytes a thread: two threads' counts share each cache line */
static struct { alignas(64) long c[4]; } padded[T];    /* each thread's counts on a line of their own */
static long copied[T][4];               /* for the local counts, copied out at the end */
static int mode;

static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}

static void *count(void *arg) {
    long me = (long)arg, lo = me * (N / T), hi = lo + N / T;
    if (mode == 0)
        for (long i = lo; i < hi; i++)
            packed[me][a[i]]++;
    else if (mode == 1)
        for (long i = lo; i < hi; i++)
            padded[me].c[a[i]]++;
    else {
        long c[4] = {0};                /* on this thread's own stack */
        for (long i = lo; i < hi; i++)
            c[a[i]]++;
        memcpy(copied[me], c, sizeof c);
    }
    return NULL;
}

int main(void) {
    const char *names[] = {"counts side by side", "a line for each", "local counts"};
    a = malloc(N);
    srand(1);
    for (long i = 0; i < N; i++)
        a[i] = rand() % 4;
    for (mode = 0; mode < 3; mode++)
        for (int threads = 1; threads <= T; threads *= 4) {
            double best = 1e9;
            for (int r = 0; r < 3; r++) {
                pthread_t t[T];
                memset(packed, 0, sizeof packed);
                memset(padded, 0, sizeof padded);
                double t0 = now();
                for (long i = 0; i < T; i++)    /* one thread: the four quarters one after another */
                    if (threads == T)
                        pthread_create(&t[i], NULL, count, (void *)i);
                    else
                        count((void *)i);
                if (threads == T)
                    for (int i = 0; i < T; i++)
                        pthread_join(t[i], NULL);
                double s = now() - t0;
                best = s < best ? s : best;
            }
            long zeros = 0;
            for (int i = 0; i < T; i++)
                zeros += mode == 0 ? packed[i][0] : mode == 1 ? padded[i].c[0] : copied[i][0];
            printf("%-20s %d thread%s %7.1f ms   (%ld zeros)\n", names[mode], threads, threads > 1 ? "s" : " ",
                   best * 1e3, zeros);
        }
    free(a);
    return 0;
}
