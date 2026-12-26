#include <stdio.h>
#include <stdlib.h>

struct node {
    int key;
    struct node *left, *right, *parent;
};

static unsigned long long state = 88172645463325252ULL;
static unsigned long long rnd(void) {             /* xorshift64, the same everywhere */
    state ^= state << 13;
    state ^= state >> 7;
    state ^= state << 17;
    return state;
}

static long long visited = 0;                     /* nodes examined */

static struct node *insert(struct node *root, int key) {
    struct node *z = malloc(sizeof *z), *y = NULL, *x = root;
    if (z == NULL) { perror("malloc"); exit(1); }
    z->key = key;
    z->left = z->right = NULL;
    while (x != NULL) {
        y = x;
        visited++;
        x = key < x->key ? x->left : x->right;
    }
    z->parent = y;
    if (y == NULL) return z;
    if (key < y->key) y->left = z; else y->right = z;
    return root;
}

static struct node *search(struct node *x, int key) {
    while (x != NULL) {
        visited++;
        if (key == x->key) return x;
        x = key < x->key ? x->left : x->right;
    }
    return NULL;
}

static int height(const struct node *x) {          /* safe here: the tree is not deep */
    if (x == NULL) return -1;
    int a = height(x->left), b = height(x->right);
    return 1 + (a > b ? a : b);
}

static void destroy(struct node *x) {               /* postorder: children first */
    if (x == NULL) return;
    destroy(x->left);
    destroy(x->right);
    free(x);
}

int main(void) {
    const int n = 1000000;
    int *keys = malloc(n * sizeof *keys);
    if (keys == NULL) return 1;
    for (int i = 0; i < n; i++) keys[i] = i;
    for (int i = n - 1; i > 0; i--) {               /* Fisher-Yates shuffle */
        int j = (int)(rnd() % (unsigned long long)(i + 1));
        int t = keys[i]; keys[i] = keys[j]; keys[j] = t;
    }
    printf("sizeof(struct node) = %zu bytes, sizeof(int) = %zu bytes\n",
           sizeof(struct node), sizeof(int));
    printf("%d nodes: %.0f MB of nodes, against %.0f MB for an array of the keys\n", n,
           n * (double)sizeof(struct node) / 1e6, n * (double)sizeof(int) / 1e6);

    struct node *root = NULL;
    for (int i = 0; i < n; i++) root = insert(root, keys[i]);
    printf("height %d (a perfectly balanced tree would have height 19)\n",
           height(root));
    visited = 0;
    for (int i = 0; i < n; i++)
        if (search(root, i) == NULL) return 1;
    printf("a successful search examines %.2f nodes on average\n", visited / (double)n);
    destroy(root);
    free(keys);
    return 0;
}
