/* avl.h: an AVL tree of long long keys (Session 13, extension). Each node keeps its height; after an insertion, every
 * node on the way back up whose balance factor (the height of its left subtree minus that of its right, as in
 * Lecture 19) has become 2 or -2 is rebalanced by one or two rotations. */
#ifndef AVL_H
#define AVL_H
#include <stddef.h>

typedef struct ANode {
    long long key;
    int height;                 /* of the subtree rooted here: a leaf has height 0 */
    struct ANode *left, *right;
} ANode;

typedef struct {
    ANode *root;
    size_t n;
    long long rotations;        /* single rotations made so far (a double rotation counts 2) */
} Avl;

void avl_init(Avl *t);
void avl_free(Avl *t);
int avl_insert(Avl *t, long long key);      /* 1 if inserted, 0 if already there, -1 if out of memory */
int avl_contains(const Avl *t, long long key);
int avl_height(const Avl *t);               /* -1 if empty */
int avl_check(const Avl *t);                /* 1 if the keys are in order, the heights right and every balance in
                                               -1 .. 1; else 0 (for the tests) */
ANode *rotate_right(ANode *y);              /* returns the new root of the subtree */
ANode *rotate_left(ANode *x);
ANode *rebalance(Avl *t, ANode *p);         /* fixes p's height; rotates if its balance factor is 2 or -2 */
#endif
