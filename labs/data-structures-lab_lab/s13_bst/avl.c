/* avl.c: an AVL tree (Session 13, extension). The insertion is recursive: its depth is the height of the tree, at
 * most about 1.44 log2 n, so recursion is safe here. */
#include "bench.h"
#include "avl.h"

static int ht(const ANode *p) {
    return p == NULL ? -1 : p->height;
}

static void fix_height(ANode *p) {
    int l = ht(p->left), r = ht(p->right);
    p->height = 1 + (l > r ? l : r);
}

void avl_init(Avl *t) {
    *t = (Avl){NULL, 0, 0};
}

static void free_nodes(ANode *p) {
    if (p != NULL) {
        free_nodes(p->left);
        free_nodes(p->right);
        cfree(p);
    }
}

void avl_free(Avl *t) {
    free_nodes(t->root);
    avl_init(t);
}

ANode *rotate_right(ANode *y) {
    /* TODO 13.11: x = y's left child moves up; x's right subtree becomes y's left; fix the heights, y's first */
    return y;
}

ANode *rotate_left(ANode *x) {
    /* TODO 13.12: The mirror image of rotate_right */
    return x;
}

ANode *rebalance(Avl *t, ANode *p) {
    fix_height(p);
    int bal = ht(p->left) - ht(p->right);      /* the balance factor of Lecture 19: left minus right */
    /* TODO 13.13: Balance +2 (left heavy): if the left child leans right, rotate it left first (LR); then rotate p right. Balance -2: the mirror */
    (void)t; (void)bal;
    return p;
}

static ANode *insert(Avl *t, ANode *p, long long key, int *res) {
    if (p == NULL) {
        ANode *q = cmalloc(sizeof *q);
        if (q == NULL) {
            *res = -1;
            return NULL;
        }
        *q = (ANode){key, 0, NULL, NULL};
        *res = 1;
        return q;
    }
    if (key == p->key) {
        *res = 0;
        return p;
    }
    if (key < p->key)
        p->left = insert(t, p->left, key, res);
    else
        p->right = insert(t, p->right, key, res);
    return rebalance(t, p);                     /* on the way back up */
}

int avl_insert(Avl *t, long long key) {
    int res = 0;
    t->root = insert(t, t->root, key, &res);
    if (res == 1)
        t->n++;
    return res;
}

int avl_contains(const Avl *t, long long key) {
    for (const ANode *p = t->root; p != NULL; p = key < p->key ? p->left : p->right)
        if (key == p->key)
            return 1;
    return 0;
}

int avl_height(const Avl *t) {
    return ht(t->root);
}

static int check(const ANode *p, const long long *lo, const long long *hi) {
    if (p == NULL)
        return 1;
    if ((lo && p->key <= *lo) || (hi && p->key >= *hi))
        return 0;
    int l = ht(p->left), r = ht(p->right);
    if (p->height != 1 + (l > r ? l : r) || r - l < -1 || r - l > 1)
        return 0;
    return check(p->left, lo, &p->key) && check(p->right, &p->key, hi);
}

int avl_check(const Avl *t) {
    return check(t->root, NULL, NULL);
}
