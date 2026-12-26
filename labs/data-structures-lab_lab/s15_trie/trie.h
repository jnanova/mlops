/* trie.h: a trie of words of the letters a to z, each word with a count (Session 15). A node has 26 links, one for
 * each letter, and the count of the word that ends at it, 0 if no word ends there. The root is the node of the
 * empty string. */
#ifndef TRIE_H
#define TRIE_H
#include <stddef.h>

#define ALPHA 26
#define MAXW 32                         /* room for the longest word, 31 letters, and its '\0' */

typedef struct TNode {
    struct TNode *next[ALPHA];          /* next[c] is the child for the letter 'a' + c, or NULL */
    long long count;                    /* > 0 if a word ends here */
} TNode;

typedef struct {
    TNode *root;
    size_t nodes, words;                /* the nodes (with the root), and the distinct words */
    long long visits;                   /* the nodes visited by trie_prefix and autocomplete */
} Trie;

int trie_init(Trie *t);                 /* an empty trie (just the root); -1 if memory ran out */
void trie_free(Trie *t);
int trie_add(Trie *t, const char *w, long long count);
                                        /* adds count (> 0) to the count of w: 1 if w is new, 0 if it was there,
                                           -1 if w is empty, too long or not all a..z, or memory ran out */
long long trie_count(const Trie *t, const char *w);     /* the count of w, 0 if it is not there */

/* The words that begin with p, in alphabetical order, at most max of them, into out, and their counts into counts.
 * Either may be NULL: what it would hold is then not stored. Returns how many words were found. */
size_t trie_prefix(Trie *t, const char *p, char (*out)[MAXW], long long *counts, size_t max);

/* The k most frequent words that begin with p, most frequent first, and of equal counts the alphabetically first
 * first. Uses top_k of Session 14 (../s14_heap/heap.c). Returns how many were found (at most k); -1 if memory ran
 * out. */
long long autocomplete(Trie *t, const char *p, size_t k, char (*out)[MAXW], long long *counts);
#endif
