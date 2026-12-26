/* bench_trie.c: tries measured (Session 15): the nodes and the memory of a trie of made-up words, prefix queries
 * against a scan of all the words, and autocomplete on the counts of the corpus. */
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "rng.h"
#include "trie.h"

/* made-up words of one to four syllables, made as make_vocab in data/make_data.py and make_word in bench_trie.py */
static const char *ONS[] = {"b", "d", "f", "g", "k", "l", "m", "n", "p", "r", "s", "t", "v", "z", "ch", "sh", "th",
                            "tr", "pl", "gr"};
static const char *VOW[] = {"a", "e", "i", "o", "u", "ai", "ou", "ee"};
static const char *COD[] = {"", "", "", "n", "r", "s", "l", "m", "t", "k"};

static void make_word(char *w) {
    int k = rng_below(3) ? 1 + (int)rng_below(4) : 2;
    w[0] = '\0';
    for (int i = 0; i < k; i++) {
        strcat(w, ONS[rng_below(20)]);
        strcat(w, VOW[rng_below(8)]);
    }
    strcat(w, COD[rng_below(10)]);
}

static char (*W)[MAXW];                  /* the words added, in order */
static size_t N;
static Trie T;

/* The words of the sorted array a[0..n-1] that begin with p are a[lo..hi-1]: lo is the first word not before p, hi
 * the first word after lo that does not begin with p (binary searches for a boundary, as in Session 3). */
static size_t prefix_range(char (*a)[MAXW], size_t n, const char *p) {
    size_t pl = strlen(p), lo = 0, hi = n;
    while (lo < hi) {                                    /* the first a[i] >= p */
        size_t mid = lo + (hi - lo) / 2;
        if (strcmp(a[mid], p) < 0)
            lo = mid + 1;
        else
            hi = mid;
    }
    size_t l2 = lo, h2 = n;
    while (l2 < h2) {                                    /* the first a[i] after lo that does not begin with p */
        size_t mid = l2 + (h2 - l2) / 2;
        if (strncmp(a[mid], p, pl) == 0)
            l2 = mid + 1;
        else
            h2 = mid;
    }
    return l2 - lo;
}

static double median5(double *t) {
    for (int i = 1; i < 5; i++)                          /* insertion sort of five times */
        for (int j = i; j > 0 && t[j] < t[j - 1]; j--) {
            double x = t[j];
            t[j] = t[j - 1];
            t[j - 1] = x;
        }
    return t[2];
}

int main(void) {
    printf("tries of n made-up words (seed 33); a node is %zu bytes: 26 links of 8 bytes and a count\n",
           sizeof(TNode));
    printf("%9s %9s %9s %8s %8s %10s %8s %9s\n", "n added", "distinct", "nodes", "nodes", "letters", "bytes", "MB",
           "add ns");
    printf("%9s %9s %9s %8s %8s %10s %8s %9s\n", "", "words", "", "a word", "a word", "a word", "in all", "a word");
    for (N = 1000; N <= 1000000; N *= 10) {
        W = cmalloc(N * sizeof *W);
        rng_seed(33);
        for (size_t i = 0; i < N; i++)
            make_word(W[i]);
        trie_init(&T);
        heap_reset();
        size_t before = heap_now, letters = 0;
        for (size_t i = 0; i < N; i++)
            if (trie_add(&T, W[i], 1) == 1)
                letters += strlen(W[i]);
        size_t bytes = heap_now - before;
        double t[5];
        for (int r = 0; r < 5; r++) {                    /* the time of the adds only, not of freeing */
            trie_free(&T);
            trie_init(&T);
            double t0 = now();
            for (size_t i = 0; i < N; i++)
                trie_add(&T, W[i], 1);
            t[r] = now() - t0;
        }
        double tb = median5(t);
        printf("%9zu %9zu %9zu %8.2f %8.2f %10.1f %8.2f %9.1f\n", N, T.words, T.nodes,
               (double)T.nodes / (double)T.words, (double)letters / (double)T.words,
               (double)(bytes + sizeof(TNode)) / (double)T.words, (double)(bytes + sizeof(TNode)) / 1e6,
               1e9 * tb / (double)N);
        if (N < 1000000) {
            trie_free(&T);
            cfree(W);
        }
    }

    /* prefix queries on the trie of a million words: the prefixes are the first L letters of random new words */
    size_t D = T.words;
    char (*all)[MAXW] = cmalloc(D * sizeof *all);
    trie_prefix(&T, "", all, NULL, D);                   /* every word, in alphabetical order */
    printf("\nprefix queries on the trie above (%zu words): 100 random prefixes of each length. The trie walks to the "
           "prefix\nand visits its subtree; the scan compares the prefix with every word (strncmp); the sorted array "
           "finds the\nfirst and the last word of the prefix by binary search. The times are for counting the words "
           "found.\n", D);
    printf("%7s %12s %14s %12s %12s %12s\n", "length", "words found", "nodes visited", "trie us", "scan us",
           "sorted us");
    printf("%7s %12s %14s %12s %12s %12s\n", "", "a query", "a query", "a query", "a query", "a query");
    rng_seed(34);
    for (size_t len = 1; len <= 4; len++) {
        char pre[100][MAXW], w[MAXW];
        for (int q = 0; q < 100; q++) {
            make_word(w);
            w[len < strlen(w) ? len : strlen(w)] = '\0';
            strcpy(pre[q], w);
        }
        double tt[5], ts[5], tb[5];
        long long found = 0, visits = 0, sfound = 0, bfound = 0;
        for (int r = 0; r < 5; r++) {
            found = 0;
            T.visits = 0;
            double t0 = now();
            for (int q = 0; q < 100; q++)
                found += (long long)trie_prefix(&T, pre[q], NULL, NULL, D);
            tt[r] = now() - t0;
            visits = T.visits;
            sfound = 0;
            t0 = now();
            for (int q = 0; q < 100; q++) {
                size_t pl = strlen(pre[q]);
                for (size_t i = 0; i < D; i++)
                    sfound += strncmp(all[i], pre[q], pl) == 0;
            }
            ts[r] = now() - t0;
            bfound = 0;
            t0 = now();
            for (int q = 0; q < 100; q++)
                bfound += (long long)prefix_range(all, D, pre[q]);
            tb[r] = now() - t0;
        }
        if (sfound != found || bfound != found)
            printf("the scan, the sorted array and the trie disagree!\n");
        printf("%7zu %12.1f %14.1f %12.1f %12.1f %12.2f\n", len, found / 100.0, visits / 100.0,
               1e6 * median5(tt) / 100, 1e6 * median5(ts) / 100, 1e6 * median5(tb) / 100);
    }
    cfree(all);
    trie_free(&T);
    cfree(W);

    /* autocomplete on the words of the corpus and their counts */
    FILE *f = fopen("../data/wordcounts.txt", "r");
    if (f == NULL) {
        printf("\n../data/wordcounts.txt not found\n");
        return 0;
    }
    trie_init(&T);
    char w[MAXW];
    long long c;
    while (fscanf(f, "%31s %lld", w, &c) == 2)
        trie_add(&T, w, c);
    fclose(f);
    printf("\nautocomplete on data/wordcounts.txt (%zu words, %zu nodes): the 5 most frequent words of each prefix\n",
           T.words, T.nodes);
    const char *pre[] = {"ch", "s", "tr", "pla", "z"};
    for (int q = 0; q < 5; q++) {
        char out[5][MAXW];
        long long cnt[5];
        size_t m = trie_prefix(&T, pre[q], NULL, NULL, T.words);
        double t[5];
        long long got = 0;
        for (int r = 0; r < 5; r++) {
            double t0 = now();
            got = autocomplete(&T, pre[q], 5, out, cnt);
            t[r] = now() - t0;
        }
        printf("%-4s (%4zu words, %6.1f us):", pre[q], m, 1e6 * median5(t));
        for (long long i = 0; i < got; i++)
            printf(" %s %lld%s", out[i], cnt[i], i + 1 < got ? "," : "\n");
    }
    trie_free(&T);
    return 0;
}
