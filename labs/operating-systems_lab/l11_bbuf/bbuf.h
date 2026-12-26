/* bbuf.h: the bounded buffer (Lab 11).
 *
 * A bounded buffer holds at most cap items, in a ring. Producers put items in, consumers get them out; a producer
 * waits while it is full, a consumer while it is empty. When the producers have finished they close it: the
 * consumers then take what is left, and get NULL after that.
 *
 *   bb_init(b, cap), bb_destroy(b)   (given)
 *   bb_put(b, item)        waits while full; puts the item: 0, or -1 if the buffer is closed      (step 11.1)
 *   bb_get(b)              waits while empty and open; takes the oldest item; NULL when closed and empty (11.2)
 *   bb_close(b)            no more puts; wakes every waiting thread                             (step 11.3)
 *   parse_parallel(csv, nworkers, cap, batch, &st)   one thread reads the table and puts its lines into the
 *                          buffer, batch lines at a time; nworkers threads parse them; their counts by
 *                          Nutri-Score grade are added up                                       (step 11.4)
 *   sb_*                   the same buffer with two semaphores (slots, items) and a mutex        (step 11.5)
 */
#ifndef BBUF_H
#define BBUF_H
#include <pthread.h>
#include <semaphore.h>

struct bbuf {
    void **items;               /* the ring: cap places */
    int cap, head, count;       /* the oldest item is at head; count items in all */
    int closed;
    pthread_mutex_t lock;       /* guards everything here */
    pthread_cond_t not_full;    /* signalled when an item is taken */
    pthread_cond_t not_empty;   /* signalled when an item is put, or the buffer is closed */
    long waits_full, waits_empty;   /* how often a thread had to wait: for the experiments */
};

int bb_init(struct bbuf *b, int cap);
void bb_destroy(struct bbuf *b);
int bb_put(struct bbuf *b, void *item);
void *bb_get(struct bbuf *b);
void bb_close(struct bbuf *b);

struct grade_stats {
    long n[6];                  /* products with grade a, b, c, d, e, and with none ('-') */
    long with_sugars[6];        /* those of them whose sugars are given (a missing value is not a 0) */
    double sugars[6];           /* the sum of their sugars */
    long lines;
};
int parse_serial(const char *csv, struct grade_stats *st);
int parse_parallel(const char *csv, int nworkers, int cap, int batch, struct grade_stats *st);

struct sbuf {
    void **items;
    int cap, head, tail;
    sem_t slots;                /* free places: a producer takes one before it puts */
    sem_t full;                 /* items: a consumer takes one before it gets */
    pthread_mutex_t lock;       /* guards head and tail */
};
int sb_init(struct sbuf *s, int cap);
void sb_destroy(struct sbuf *s);
void sb_put(struct sbuf *s, void *item);
void *sb_get(struct sbuf *s);
#endif
