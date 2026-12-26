/* bst.c: a binary search tree (Session 13). Insertion, search and deletion are loops that walk down the tree with a
 * pointer to a link (BNode **), as sl_delete did in Session 6, so the root needs no special case. The in-order walk
 * and the range query are recursive: their depth is the height of the tree. */
#include "bench.h"
#include "bst.h"

void bst_init(Bst *t) {
    *t = (Bst){NULL, 0, 0, 0};
}

void bst_free(Bst *t) {
    BNode *p = t->root;
    while (p != NULL) {                         /* rotate left children up until p has none, then free p */
        if (p->left != NULL) {
            BNode *l = p->left;
            p->left = l->right;
            l->right = p;
            p = l;
        } else {
            BNode *r = p->right;
            cfree(p);
            p = r;
        }
    }
    bst_init(t);
}

int bst_insert(Bst *t, long long key) {
    /* TODO 13.1: Walk down from &t->root, comparing and following left or right links, until an empty link; hang a new node there */
    (void)t; (void)key;
    return -1;
}

int bst_contains(Bst *t, long long key) {
    /* TODO 13.2: Walk down from the root, counting one comparison for each node, until the key or NULL */
    (void)t; (void)key;
    return 0;
}

static size_t walk(const BNode *p, long long *out, size_t k) {
    /* TODO 13.3: The left subtree, then the node, then the right subtree; k is the number of keys written so far */
    (void)p; (void)out;
    return k;
}

size_t bst_inorder(const Bst *t, long long *out) {
    return walk(t->root, out, 0);
}

static size_t range_walk(Bst *t, const BNode *p, long long lo, long long hi, long long *out, size_t k) {
    /* TODO 13.4: As the walk, but go left only if the key is above lo, and right only if it is below hi */
    (void)t; (void)p; (void)lo; (void)hi; (void)out;
    return k;
}

size_t bst_range(Bst *t, long long lo, long long hi, long long *out) {
    return range_walk(t, t->root, lo, hi, out, 0);
}

int bst_delete(Bst *t, long long key) {
    BNode **link = &t->root;                    /* find the link that points to the node with the key */
    while (*link != NULL && (*link)->key != key) {
        t->compares++;
        link = key < (*link)->key ? &(*link)->left : &(*link)->right;
    }
    if (*link == NULL)
        return 0;
    t->compares++;                              /* the comparison that found the key */
    BNode *d = *link;
    /* TODO 13.5: No left child: its right child takes its place (and the mirror). Two children: unlink the successor, the leftmost node of the right subtree, and put it in d's place */
    /* (the node is not unlinked yet) */
    return 0;
    cfree(d);
    t->n--;
    return 1;
}

int bst_height(const Bst *t) {
    if (t->root == NULL)
        return -1;
    /* a breadth-first walk, one level at a time, so that a tree of any height is safe */
    BNode **cur = cmalloc(t->n * sizeof *cur), **next = cmalloc(t->n * sizeof *next);
    size_t m = 1;
    cur[0] = t->root;
    int h = -1;
    while (m > 0) {
        size_t k = 0;
        for (size_t i = 0; i < m; i++) {
            if (cur[i]->left != NULL)
                next[k++] = cur[i]->left;
            if (cur[i]->right != NULL)
                next[k++] = cur[i]->right;
        }
        BNode **tmp = cur;
        cur = next;
        next = tmp;
        m = k;
        h++;
    }
    cfree(cur);
    cfree(next);
    return h;
}
