/* bbuf.c: the bounded buffer (see bbuf.h). */
#include "bbuf.h"
#include "labutil.h"
#include "csv.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int bb_init(struct bbuf *b, int cap) {
    memset(b, 0, sizeof *b);
    b->items = malloc((size_t)cap * sizeof *b->items);
    b->cap = cap;
    pthread_mutex_init(&b->lock, NULL);
    pthread_cond_init(&b->not_full, NULL);
    pthread_cond_init(&b->not_empty, NULL);
    return b->items ? 0 : -1;
}

void bb_destroy(struct bbuf *b) {
    pthread_mutex_destroy(&b->lock);
    pthread_cond_destroy(&b->not_full);
    pthread_cond_destroy(&b->not_empty);
    free(b->items);
}

int bb_put(struct bbuf *b, void *item) {
    pthread_mutex_lock(&b->lock);
    /* TODO 11.1: While full and open, wait on not_full (count the wait); if closed, -1; else store, count++, signal */
    (void)item;
    TODO("11.1");
    pthread_mutex_unlock(&b->lock);
    return 0;
}

void *bb_get(struct bbuf *b) {
    void *item = NULL;
    pthread_mutex_lock(&b->lock);
    /* TODO 11.2: While empty and open, wait on not_empty (count it); if empty now, NULL; else take items[head], signal */
    TODO("11.2");
    pthread_mutex_unlock(&b->lock);
    return item;
}

void bb_close(struct bbuf *b) {
    pthread_mutex_lock(&b->lock);
    /* TODO 11.3: Set closed; broadcast both conditions, so that every waiting producer and consumer wakes up */
    TODO("11.3");
    pthread_mutex_unlock(&b->lock);
}

/* Adds one line of the table to the counts. */
static void count_line(char *line, struct grade_stats *st) {
    char *f[NCOLS + 1];
    if (csv_split(line, f, NCOLS + 1) != NCOLS)
        return;
    const char *g = f[COL_GRADE];
    int k = g[0] >= 'a' && g[0] <= 'e' && g[1] == '\0' ? g[0] - 'a' : 5;
    st->n[k]++;
    if (f[COL_SUGARS][0] != '\0') {
        st->with_sugars[k]++;
        st->sugars[k] += atof(f[COL_SUGARS]);
    }
    st->lines++;
}

int parse_serial(const char *csv, struct grade_stats *st) {
    FILE *in = fopen(csv, "r");
    if (in == NULL)
        return -1;
    memset(st, 0, sizeof *st);
    char *line = NULL;
    size_t cap = 0;
    if (getline(&line, &cap, in) > 0)   /* the header */
        while (getline(&line, &cap, in) > 0)
            count_line(line, st);
    free(line);
    fclose(in);
    return 0;
}

struct batch {                          /* lines travel through the buffer in batches */
    int n;
    char *line[];               /* n lines, each malloc'ed */
};

struct worker {
    pthread_t tid;
    struct bbuf *b;
    struct grade_stats st;      /* each worker's own counts: no sharing, no lock */
};

static void *parse_worker(void *arg) {
    struct worker *w = arg;
    memset(&w->st, 0, sizeof w->st);
    /* TODO 11.4: Get batches until NULL; count each line of a batch into w->st with count_line; free lines and batch */
    (void)count_line;
    TODO("11.4");
    return NULL;
}

int parse_parallel(const char *csv, int nworkers, int cap, int batch, struct grade_stats *st) {
    FILE *in = fopen(csv, "r");
    if (in == NULL)
        return -1;
    struct bbuf b;
    bb_init(&b, cap);
    struct worker *w = calloc((size_t)nworkers, sizeof *w);
    for (int i = 0; i < nworkers; i++) {
        w[i].b = &b;
        if (pthread_create(&w[i].tid, NULL, parse_worker, &w[i]) != 0)
            die("parse_parallel: pthread_create");
    }
    char *line = NULL;
    size_t lcap = 0;
    ssize_t len;
    struct batch *bt = NULL;
    if (getline(&line, &lcap, in) > 0)          /* the header */
        while ((len = getline(&line, &lcap, in)) > 0) {
            if (bt == NULL) {
                bt = malloc(sizeof *bt + (size_t)batch * sizeof bt->line[0]);
                bt->n = 0;
            }
            bt->line[bt->n++] = strndup(line, (size_t)len);    /* its own copy: the worker frees it */
            if (bt->n == batch) {
                bb_put(&b, bt);
                bt = NULL;
            }
        }
    if (bt != NULL)
        bb_put(&b, bt);                         /* the last batch, not full */
    free(line);
    fclose(in);
    bb_close(&b);                               /* no more lines: the workers drain the buffer and stop */
    memset(st, 0, sizeof *st);
    for (int i = 0; i < nworkers; i++) {
        pthread_join(w[i].tid, NULL);
        for (int k = 0; k < 6; k++) {
            st->n[k] += w[i].st.n[k];
            st->with_sugars[k] += w[i].st.with_sugars[k];
            st->sugars[k] += w[i].st.sugars[k];
        }
        st->lines += w[i].st.lines;
    }
    free(w);
    bb_destroy(&b);
    return 0;
}

int sb_init(struct sbuf *s, int cap) {
    s->items = malloc((size_t)cap * sizeof *s->items);
    s->cap = cap;
    s->head = s->tail = 0;
    sem_init(&s->slots, 0, (unsigned)cap);      /* all places free */
    sem_init(&s->full, 0, 0);                   /* no items */
    pthread_mutex_init(&s->lock, NULL);
    return s->items ? 0 : -1;
}

void sb_destroy(struct sbuf *s) {
    sem_destroy(&s->slots);
    sem_destroy(&s->full);
    pthread_mutex_destroy(&s->lock);
    free(s->items);
}

void sb_put(struct sbuf *s, void *item) {
    /* TODO 11.5: sem_wait slots; under the lock store at tail and move tail on; sem_post full */
    (void)s; (void)item;
    TODO("11.5");
}

void *sb_get(struct sbuf *s) {
    sem_wait(&s->full);
    pthread_mutex_lock(&s->lock);
    void *item = s->items[s->head];
    s->head = (s->head + 1) % s->cap;
    pthread_mutex_unlock(&s->lock);
    sem_post(&s->slots);
    return item;
}
