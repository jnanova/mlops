/* huff.c: Huffman codes of the bytes of a text (Session 21). */
#include "huff.h"
#include "heap.h"

static int new_node(Huff *h, long long freq, int left, int right, int sym) {
    HNode *v = &h->node[h->nodes];
    v->freq = freq;
    v->left = left;
    v->right = right;
    v->sym = sym;
    return h->nodes++;
}

int huff_build(Huff *h, const long long freq[256]) {
    Heap q;
    heap_init(&q);
    h->nodes = 0;
    h->root = -1;
    for (int c = 0; c < 256; c++)               /* the leaves, in increasing order of the byte, into the heap */
        if (freq[c] > 0 && heap_push(&q, (Item){freq[c], new_node(h, freq[c], -1, -1, c)}) < 0) {
            heap_free(&q);
            return -1;
        }
    if (q.n == 0) {                             /* an empty text: no tree */
        heap_free(&q);
        return 0;
    }
    /* TODO 21.2: While two or more trees are left: pop the two smallest, x and y; make a node with x on the left, y on the right and their total; push it */
    Item r;
    heap_pop(&q, &r);
    h->root = (int)r.val;
    h->compares = q.compares;
    heap_free(&q);
    return 0;
}

/* Gives every leaf below v its codeword: bits are the len bits of the path from the root to v. */
static void walk(Huff *h, int v, unsigned long long bits, int len) {
    /* TODO 21.3: At a leaf, store the codeword; else go left with a 0 added to the bits and right with a 1 */
    (void)h; (void)v; (void)bits; (void)len;
}

void huff_codes(Huff *h) {
    for (int c = 0; c < 256; c++) {
        h->len[c] = 0;
        h->code[c] = 0;
    }
    if (h->root < 0)
        return;
    if (h->node[h->root].sym >= 0) {            /* one distinct byte: the codeword 0 */
        h->len[h->node[h->root].sym] = 1;
        return;
    }
    walk(h, h->root, 0, 0);
}

size_t huff_bits(const Huff *h, const long long freq[256]) {
    size_t bits = 0;
    for (int c = 0; c < 256; c++)
        bits += (size_t)freq[c] * (size_t)h->len[c];
    return bits;
}

size_t huff_encode(const Huff *h, const unsigned char *text, size_t n, unsigned char *out) {
    size_t p = 0;                               /* bits written */
    for (size_t i = 0; i < n; i++) {
        unsigned long long w = h->code[text[i]];
        for (int b = h->len[text[i]] - 1; b >= 0; b--, p++) {
            if ((p & 7) == 0)
                out[p >> 3] = 0;
            out[p >> 3] |= (unsigned char)(((w >> b) & 1u) << (7 - (p & 7)));
        }
    }
    return p;
}

static int get_bit(const unsigned char *bits, size_t p) {
    return (bits[p >> 3] >> (7 - (p & 7))) & 1;
}

size_t huff_decode(const Huff *h, const unsigned char *bits, size_t nbits, unsigned char *out) {
    size_t k = 0;
    if (h->root < 0)
        return 0;
    /* TODO 21.4: From the root, go left on a 0 and right on a 1; at a leaf, output its byte and go back to the root */
    (void)bits; (void)nbits; (void)out; (void)get_bit;
    return k;
}
