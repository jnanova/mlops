/* bst.h: a binary search tree of long long keys, without duplicates (Session 13). Every function that compares keys
 * adds the number of key comparisons it makes to t->compares (a three-way comparison of two keys counts once), so
 * that the C and Python versions can be checked against each other and against the analysis. */
#ifndef BST_H
#define BST_H
#include <stddef.h>

typedef struct BNode {
    long long key;
    struct BNode *left, *right;
} BNode;

typedef struct {
    BNode *root;
    size_t n;                   /* the number of keys */
    long long compares;         /* key comparisons made so far */
    long long visits;           /* nodes visited by bst_range so far */
} Bst;

void bst_init(Bst *t);
void bst_free(Bst *t);                                  /* without recursion: safe for a tree of any height */
int bst_insert(Bst *t, long long key);                  /* 1 if inserted, 0 if already there, -1 if out of memory */
int bst_contains(Bst *t, long long key);                /* 1 or 0 */
size_t bst_inorder(const Bst *t, long long *out);       /* the keys in increasing order; returns t->n */
size_t bst_range(Bst *t, long long lo, long long hi, long long *out);   /* the keys in [lo, hi], in order */
int bst_delete(Bst *t, long long key);                  /* 1 if deleted, 0 if not there */
int bst_height(const Bst *t);                           /* edges on the longest path from the root; -1 if empty */
#endif
