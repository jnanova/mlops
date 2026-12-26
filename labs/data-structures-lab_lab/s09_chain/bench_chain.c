/* bench_chain.c: counting the words of the corpus with chaining, the lengths of the chains, a poor hash function,
 * and the time per operation for a million keys (Session 9). bench_chain.py prints the same counts. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bench.h"
#include "chain.h"

static char *read_file(const char *path) {
    FILE *f = fopen(path, "rb");
    if (f == NULL) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    rewind(f);
    char *s = cmalloc((size_t)size + 1);
    if (fread(s, 1, (size_t)size, f) != (size_t)size) { perror(path); exit(1); }
    s[size] = '\0';
    fclose(f);
    return s;
}

typedef struct { const char *text; ChainTab t; HashFn h; long words; } Count;

/* Counts the words of the text (separated by spaces and newlines) in a new table with 8 buckets. */
static void count_words(void *arg) {
    Count *c = arg;
    ct_free(&c->t);
    ct_init(&c->t, 8, c->h);
    c->words = 0;
    char w[64];
    for (const char *p = c->text; *p != '\0';) {
        while (*p == ' ' || *p == '\n') p++;
        size_t len = 0;
        while (*p != '\0' && *p != ' ' && *p != '\n' && len < sizeof w - 1) w[len++] = *p++;
        if (len == 0) continue;
        w[len] = '\0';
        ct_add(&c->t, w, 1);
        c->words++;
    }
}

static int by_count(const void *x, const void *y) {
    const Entry *a = *(Entry *const *)x, *b = *(Entry *const *)y;
    return a->count != b->count ? (a->count < b->count) - (a->count > b->count) : strcmp(a->key, b->key);
}

int main(void) {
    Count c = {read_file("../data/corpus.txt"), {0}, fnv1a, 0};
    ct_init(&c.t, 8, fnv1a);
    double t1 = best_of(5, count_words, &c);
    printf("corpus: %ld words, %zu distinct, %zu buckets (load %.2f), %lld resizes, %.2f compares a word\n",
           c.words, c.t.n, c.t.m, (double)c.t.n / (double)c.t.m, c.t.resizes, (double)c.t.compares / c.words);
    Entry **all = cmalloc(c.t.n * sizeof *all);
    size_t k = 0;
    for (size_t i = 0; i < c.t.m; i++)
        for (Entry *e = c.t.bucket[i]; e != NULL; e = e->next)
            all[k++] = e;
    qsort(all, k, sizeof *all, by_count);
    printf("most frequent:");
    for (size_t i = 0; i < 5; i++)
        printf("%s %s %ld", i ? "," : "", all[i]->key, all[i]->count);
    printf("\n\nlengths of the %zu chains, and the Poisson prediction m e^(-a) a^j / j!:\n", c.t.m);
    size_t hist[6];
    size_t longest = ct_chain_lengths(&c.t, hist, 5);
    double a = (double)c.t.n / (double)c.t.m, pj = exp(-a);
    /* TODO 9.9: Print hist[j] beside the Poisson prediction m pj for j = 0 .. 4, then for 5 or more */
    (void)hist; (void)a; (void)pj;
    printf("  longest chain: %zu\n\n", longest);
    cfree(all);

    Count bad = {c.text, {0}, byte_sum, 0};
    ct_init(&bad.t, 8, byte_sum);
    double t2 = best_of(5, count_words, &bad);
    ct_chain_lengths(&bad.t, hist, 5);
    printf("hash   time (ms)   compares a word   longest chain\n");
    printf("fnv1a %10.2f %17.2f %15zu\n", 1e3 * t1, (double)c.t.compares / c.words, longest);
    printf("sum   %10.2f %17.2f %15zu\n\n", 1e3 * t2, (double)bad.t.compares / bad.words,
           ct_chain_lengths(&bad.t, hist, 5));
    ct_free(&bad.t);
    ct_free(&c.t);
    cfree((char *)c.text);

    printf("%9s %10s %10s %12s\n", "keys", "add ns", "find ns", "bytes/key");
    size_t sizes[] = {10000, 100000, 1000000};
    for (int s = 0; s < 3; s++) {
        size_t n = sizes[s];
        ChainTab t;
        heap_reset();
        ct_init(&t, 8, fnv1a);
        char key[24];
        double t0 = now();
        for (size_t i = 0; i < n; i++) {
            sprintf(key, "key%zu", i);
            ct_add(&t, key, 1);
        }
        double ta = now() - t0;
        t0 = now();
        long found = 0;
        for (size_t i = 0; i < n; i++) {
            sprintf(key, "key%zu", i);
            found += ct_find(&t, key) != NULL;
        }
        double tf = now() - t0;
        printf("%9zu %10.1f %10.1f %12.1f%s\n", n, 1e9 * ta / n, 1e9 * tf / n, (double)heap_now / n,
               found == (long)n ? "" : "  (keys lost!)");
        ct_free(&t);
    }
    return 0;
}
