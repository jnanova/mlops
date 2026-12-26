/* trie.c: a trie of words with counts, prefix queries and autocomplete (Session 15). */
#include <string.h>
#include "bench.h"
#include "heap.h"
#include "trie.h"

int trie_init(Trie *t) {
    *t = (Trie){ccalloc(1, sizeof(TNode)), 1, 0, 0};
    return t->root ? 0 : -1;
}

static void free_nodes(TNode *p) {
    if (p == NULL)
        return;
    for (int c = 0; c < ALPHA; c++)
        free_nodes(p->next[c]);
    cfree(p);
}

void trie_free(Trie *t) {
    free_nodes(t->root);
    *t = (Trie){NULL, 0, 0, 0};
}

static int valid(const char *w) {                     /* 1 to MAXW-1 letters, all a..z */
    size_t n = strlen(w);
    if (n == 0 || n >= MAXW)
        return 0;
    for (size_t i = 0; i < n; i++)
        if (w[i] < 'a' || w[i] > 'z')
            return 0;
    return 1;
}

int trie_add(Trie *t, const char *w, long long count) {
    if (!valid(w) || count <= 0)
        return -1;
    TNode *p = t->root;
    /* TODO 15.1: Walk down from the root along the letters of w, making each missing node with ccalloc (all links NULL, count 0); then add count to the last node's count */
    (void)p; return -1;
}

static const TNode *find(const TNode *p, const char *s) {   /* the node of the string s, or NULL */
    /* TODO 15.2: Follow the link of each letter of s; return NULL as soon as a link is missing */
    (void)p; (void)s; return NULL;
}

long long trie_count(const Trie *t, const char *w) {
    if (!valid(w))
        return 0;
    const TNode *p = find(t->root, w);
    return p ? p->count : 0;
}

typedef struct {                       /* what the walk of a subtree collects */
    char (*out)[MAXW];
    long long *counts;
    size_t n, max;
} Found;

static void collect(Trie *t, const TNode *p, char *buf, size_t depth, Found *f) {
    /* TODO 15.3: Stop if max words are found; count the visit; if a word ends at p, store buf (ended with '\0' at depth) and its count; then walk the children in the order a to z, writing each child's letter at buf[depth] */
    (void)t; (void)p; (void)buf; (void)depth; (void)f;
}

size_t trie_prefix(Trie *t, const char *p, char (*out)[MAXW], long long *counts, size_t max) {
    size_t m = strlen(p);
    if (m >= MAXW || (m > 0 && !valid(p)))
        return 0;
    Found f = {out, counts, 0, max};
    char buf[MAXW];
    /* TODO 15.4: Find the node of the prefix p (none: no words); copy p into buf and collect the subtree from that node */
    (void)t; (void)buf; (void)collect;
    return f.n;
}

long long autocomplete(Trie *t, const char *p, size_t k, char (*out)[MAXW], long long *counts) {
    size_t cap = t->words;              /* the subtree of p cannot hold more words than the trie */
    char (*words)[MAXW] = cmalloc(cap * sizeof *words);
    long long *cnt = cmalloc(cap * sizeof *cnt);
    Item *items = cmalloc(cap * sizeof *items), *best = cmalloc(k * sizeof *best);
    long long r = -1;
    if (words && cnt && items && best) {
        /* TODO 15.5: Collect the words of p with their counts (trie_prefix); make item i = {count, -i}, so that of equal counts the alphabetically first is larger; keep the k largest with top_k and copy them out */
        (void)p; (void)out; (void)counts; (void)words; (void)cnt; (void)items; r = 0;
    }
    cfree(best);
    cfree(items);
    cfree(cnt);
    cfree(words);
    return r;
}
