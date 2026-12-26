/* huff.h: Huffman codes of the bytes of a text, built with the heap of Session 14 (Session 21). The code tree is
 * kept in an array of nodes: the leaves come first, one for each byte value that occurs, in increasing order of
 * the byte, and then the internal nodes in the order in which they are made. A codeword is the path from the root
 * to a leaf, 0 for a step to the left child and 1 for a step to the right one. */
#ifndef HUFF_H
#define HUFF_H
#include <stddef.h>

typedef struct {
    long long freq;         /* a leaf: the count of its byte; else the children's sum */
    int left, right;        /* the children of an internal node; -1 for a leaf */
    int sym;                /* the byte of a leaf, 0 .. 255; -1 for an internal node */
} HNode;

typedef struct {
    HNode node[511];        /* at most 256 leaves and 255 internal nodes */
    int nodes;              /* nodes in use */
    int root;               /* the root; -1 for an empty text */
    int len[256];           /* the length of each byte's codeword; 0: byte absent */
    unsigned long long code[256];   /* each codeword, in its len lowest bits */
    long long compares;     /* comparisons made by the heap */
} Huff;

/* Builds the code of the frequencies freq[0..255]: the leaves, then Huffman's algorithm with a min-heap of the
 * trees, keyed by (freq, node), so that ties go to the node made first. Returns -1 if memory ran out. */
int huff_build(Huff *h, const long long freq[256]);

/* Fills len and code by a walk of the tree from the root. A text with one distinct byte gets the codeword 0. A
 * codeword longer than 64 bits would need a text of more than 10^13 bytes. */
void huff_codes(Huff *h);

/* Writes the codewords of text[0..n-1] into out, packed 8 bits to a byte, first bit highest; out must have room
 * for (bits + 7) / 8 bytes, which huff_bits gives. Returns the number of bits. */
size_t huff_encode(const Huff *h, const unsigned char *text, size_t n, unsigned char *out);
size_t huff_bits(const Huff *h, const long long freq[256]);    /* the length of the encoded text in bits */

/* Decodes the first nbits bits of bits into out, which has room for the text; returns the number of bytes. */
size_t huff_decode(const Huff *h, const unsigned char *bits, size_t nbits, unsigned char *out);
#endif
