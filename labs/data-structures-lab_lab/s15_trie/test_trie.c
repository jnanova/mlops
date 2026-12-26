/* test_trie.c: tests of trie.c (Session 15). The random test uses the same seed as test_trie.py and must count the
 * same nodes and visits. */
#include <stdio.h>
#include <stdlib.h>
#include "labtest.h"
#include "rng.h"
#include "bench.h"
#include "trie.h"

static char out[4000][MAXW];
static long long cnt[4000];

static char ref[4000][8];                  /* the model of the random test: distinct words and their counts */
static long long refc[4000];
static size_t nref;

static int by_word(const void *a, const void *b) {
    return strcmp((const char *)a, (const char *)b);
}

typedef struct { const char *w; long long c; } WC;

static int by_count(const void *a, const void *b) {     /* larger count first; then alphabetical */
    const WC *x = a, *y = b;
    if (x->c != y->c)
        return x->c < y->c ? 1 : -1;
    return strcmp(x->w, y->w);
}

int main(void) {
    Trie t;
    CHECK_INT(trie_init(&t), 0);
    const char *w[] = {"to", "tea", "ted", "ten", "i", "in", "inn"};
    long long c[] = {5, 3, 7, 3, 9, 4, 1};
    for (int i = 0; i < 7; i++)
        CHECK_INT(trie_add(&t, w[i], c[i]), 1);
    CHECK_INT(t.nodes, 10);                             /* the root, t, to, te, tea, ted, ten, i, in, inn */
    CHECK_INT(t.words, 7);
    CHECK_INT(trie_add(&t, "tea", 2), 0);               /* there already: its count grows */
    CHECK_INT(trie_count(&t, "tea"), 5);
    CHECK_INT(trie_count(&t, "inn"), 1);
    CHECK_INT(trie_count(&t, "te"), 0);                 /* a node, but not a word */
    CHECK_INT(trie_count(&t, "tex"), 0);
    CHECK_INT(trie_add(&t, "Tea", 1), -1);              /* not a..z, empty, too long, a count of 0 */
    CHECK_INT(trie_add(&t, "", 1), -1);
    CHECK_INT(trie_add(&t, "abcdefghijklmnopqrstuvwxyzabcdef", 1), -1);
    CHECK_INT(trie_add(&t, "tin", 0), -1);
    CHECK_INT(t.nodes, 10);
    CHECK_INT(t.words, 7);

    t.visits = 0;
    CHECK_INT(trie_prefix(&t, "te", out, cnt, 10), 3);
    CHECK_STR(out[0], "tea");
    CHECK_STR(out[1], "ted");
    CHECK_STR(out[2], "ten");
    CHECK_INT(cnt[1], 7);
    CHECK_INT(t.visits, 4);                             /* te, tea, ted, ten */
    CHECK_INT(trie_prefix(&t, "", out, cnt, 10), 7);    /* every word, in alphabetical order */
    CHECK_STR(out[0], "i");
    CHECK_STR(out[2], "inn");
    CHECK_STR(out[6], "to");
    CHECK_INT(trie_prefix(&t, "", out, NULL, 2), 2);    /* at most 2 */
    CHECK_STR(out[1], "in");
    CHECK_INT(trie_prefix(&t, "x", out, cnt, 10), 0);
    CHECK_INT(trie_prefix(&t, "tex", out, cnt, 10), 0);
    CHECK_INT(trie_prefix(&t, "T", out, cnt, 10), 0);

    CHECK_INT(autocomplete(&t, "te", 2, out, cnt), 2);
    CHECK_STR(out[0], "ted");
    CHECK_STR(out[1], "tea");
    CHECK_INT(autocomplete(&t, "", 3, out, cnt), 3);    /* tea and to both have 5: tea comes first */
    CHECK_STR(out[0], "i");
    CHECK_STR(out[1], "ted");
    CHECK_STR(out[2], "tea");
    CHECK_INT(cnt[2], 5);
    CHECK_INT(autocomplete(&t, "t", 10, out, cnt), 4);
    CHECK_STR(out[3], "ten");
    CHECK_INT(autocomplete(&t, "q", 3, out, cnt), 0);
    trie_free(&t);
    CHECK_INT(heap_now, 0);

    /* 3000 random words of the letters a, b, c, one to six letters long, with counts 1 to 5 (seed 32), against a
     * model: an array of the distinct words */
    CHECK_INT(trie_init(&t), 0);
    rng_seed(32);
    int bad = 0;
    for (int s = 0; s < 3000; s++) {
        char x[8];
        size_t len = 1 + rng_below(6);
        for (size_t i = 0; i < len; i++)
            x[i] = (char)('a' + rng_below(3));
        x[len] = '\0';
        long long k = 1 + (long long)rng_below(5);
        size_t j = 0;
        while (j < nref && strcmp(ref[j], x) != 0)
            j++;
        if (j == nref) {
            strcpy(ref[nref], x);
            refc[nref++] = 0;
        }
        bad += trie_add(&t, x, k) != (refc[j] == 0);
        refc[j] += k;
    }
    for (size_t j = 0; j < nref; j++)
        bad += trie_count(&t, ref[j]) != refc[j];
    CHECK_INT(t.words, nref);
    /* every prefix of up to two letters: trie_prefix against the sorted model, and autocomplete against a sort by
     * count */
    WC *sel = malloc(nref * sizeof *sel);
    long long *srt = malloc(nref * sizeof *srt);
    char (*sw)[8] = malloc(nref * sizeof *sw);
    for (size_t j = 0; j < nref; j++) {                 /* the model sorted by word, with its counts */
        strcpy(sw[j], ref[j]);
    }
    qsort(sw, nref, sizeof *sw, by_word);
    for (size_t j = 0; j < nref; j++)
        for (size_t i = 0; i < nref; i++)
            if (strcmp(ref[i], sw[j]) == 0)
                srt[j] = refc[i];
    const char *pre[] = {"", "a", "b", "c", "aa", "ab", "ac", "ba", "bb", "bc", "ca", "cb", "cc"};
    t.visits = 0;
    for (int q = 0; q < 13; q++) {
        size_t plen = strlen(pre[q]), m = 0;
        for (size_t j = 0; j < nref; j++)
            if (strncmp(sw[j], pre[q], plen) == 0)
                sel[m++] = (WC){sw[j], srt[j]};
        size_t got = trie_prefix(&t, pre[q], out, cnt, 4000);
        bad += got != m;
        for (size_t i = 0; i < m && i < got; i++)
            bad += strcmp(out[i], sel[i].w) != 0 || cnt[i] != sel[i].c;
        qsort(sel, m, sizeof *sel, by_count);
        long long ga = autocomplete(&t, pre[q], 5, out, cnt);
        bad += ga != (long long)(m < 5 ? m : 5);
        for (long long i = 0; i < ga; i++)
            bad += strcmp(out[i], sel[i].w) != 0 || cnt[i] != sel[i].c;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(t.nodes, 740);                           /* the same as test_trie.py */
    CHECK_INT(t.visits, 4430);
    free(sw);
    free(srt);
    free(sel);
    trie_free(&t);
    CHECK_INT(heap_now, 0);
    return report("test_trie");
}
