/* bench_huff.c: Huffman codes measured (Session 21): the code of data/corpus.txt against a fixed-length code and the
 * entropy, its codewords against the information of each byte, the time to build, encode and decode, and the cost of
 * coding the corpus with a code made for other data, that of data/wordcounts.txt. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "bench.h"
#include "huff.h"

static Huff h, h2;

static unsigned char *read_file(const char *name, size_t *n) {
    FILE *f = fopen(name, "rb");
    if (f == NULL)
        return NULL;
    fseek(f, 0, SEEK_END);
    long size = ftell(f);
    fseek(f, 0, SEEK_SET);
    unsigned char *t = cmalloc((size_t)size + 1);
    if (t != NULL)
        *n = fread(t, 1, (size_t)size, f);
    fclose(f);
    return t;
}

static void count(const unsigned char *t, size_t n, long long freq[256]) {
    for (int c = 0; c < 256; c++)
        freq[c] = 0;
    for (size_t i = 0; i < n; i++)
        freq[t[i]]++;
}

static const char *show(int c) {                /* a byte as the code table prints it */
    static char s[8];
    if (c == ' ')
        return "space";
    if (c == '\n')
        return "newline";
    sprintf(s, "%c", c);
    return s;
}

typedef struct {
    const unsigned char *text, *bits;
    unsigned char *out;
    size_t n, nbits, got;
    long long freq[256];
} Job;

static void run_build(void *p) {
    Job *j = p;
    count(j->text, j->n, j->freq);
    huff_build(&h2, j->freq);
    huff_codes(&h2);
}

static void run_encode(void *p) {
    Job *j = p;
    j->got = huff_encode(&h, j->text, j->n, j->out);
}

static void run_decode(void *p) {
    Job *j = p;
    j->got = huff_decode(&h, j->bits, j->nbits, j->out);
}

static int by_count(const void *x, const void *y) {     /* bytes by decreasing count, then increasing byte */
    int a = *(const int *)x, b = *(const int *)y;
    if (h.node[a].freq != h.node[b].freq)
        return (h.node[a].freq < h.node[b].freq) - (h.node[a].freq > h.node[b].freq);
    return (h.node[a].sym > h.node[b].sym) - (h.node[a].sym < h.node[b].sym);
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    long long freq[256] = {0};
    freq['a'] = 2;
    freq['b'] = 1;
    freq['c'] = 1;
    huff_build(&h, freq);
    huff_codes(&h);
    if (h.root < 0 || h.node[h.root].freq != 4 || h.len['a'] != 1 || h.len['c'] != 2) {
        printf("the code of a a b c is not a = 0, b = 10, c = 11: write steps 21.2 and 21.3 first\n");
        return 1;
    }

    size_t n = 0;
    unsigned char *text = read_file("../data/corpus.txt", &n);
    if (text == NULL) {
        printf("cannot read ../data/corpus.txt\n");
        return 1;
    }
    count(text, n, freq);
    huff_build(&h, freq);
    huff_codes(&h);
    int m = 0, leaves[256];
    double H = 0;
    for (int c = 0; c < 256; c++)
        if (freq[c] > 0) {
            double p = (double)freq[c] / (double)n;
            H -= p * log2(p);
            leaves[m++] = c;
        }
    int fixed = 0;
    while ((1 << fixed) < m)
        fixed++;
    size_t bits = huff_bits(&h, freq);
    printf("../data/corpus.txt: %zu bytes, %d distinct; the heap made %lld comparisons\n", n, m, h.compares);
    printf("%-26s %12s %12s\n", "", "bits a byte", "bytes");
    printf("%-26s %12d %12zu\n", "as stored (ASCII)", 8, n);
    printf("%-26s %12d %12zu\n", "fixed-length code", fixed, (n * (size_t)fixed + 7) / 8);
    printf("%-26s %12.4f %12zu\n", "Huffman code", (double)bits / (double)n, (bits + 7) / 8);
    printf("%-26s %12.4f %12.0f\n", "entropy", H, ceil(H * (double)n / 8));

    printf("\nthe code, most frequent byte first: count, probability p, information -log2 p,\n"
           "and the codeword\n");
    for (int i = 0; i < m; i++)                 /* the leaves are nodes 0 .. m-1, one for each byte */
        leaves[i] = i;
    qsort(leaves, (size_t)m, sizeof leaves[0], by_count);
    for (int i = 0; i < m; i++) {
        int c = h.node[leaves[i]].sym;
        double p = (double)freq[c] / (double)n;
        printf("%-8s %7lld %8.5f %7.3f  ", show(c), freq[c], p, -log2(p));
        for (int b = h.len[c] - 1; b >= 0; b--)
            putchar('0' + (int)((h.code[c] >> b) & 1u));
        putchar('\n');
    }

    Job j = {text, NULL, cmalloc(n + 1), n, 0, 0, {0}};
    unsigned char *enc = cmalloc(bits / 8 + 1);
    if (j.out == NULL || enc == NULL) {
        printf("out of memory\n");
        return 1;
    }
    double tb = best_of(5, run_build, &j);
    j.out = enc;
    double te = best_of(5, run_encode, &j);
    j.bits = enc;
    j.nbits = j.got;
    unsigned char *dec = cmalloc(n + 1);
    j.out = dec;
    double td = best_of(5, run_decode, &j);
    printf("\nmedian of 5 runs: count, build and codewords %.2f ms; encode %.2f ms (%.0f MB/s);\n"
           "decode %.2f ms (%.0f MB/s); decoded text %s the corpus\n", 1e3 * tb, 1e3 * te, (double)n / te / 1e6,
           1e3 * td, (double)n / td / 1e6, j.got == n && memcmp(dec, text, n) == 0 ? "equal to" : "DIFFERENT FROM");

    size_t n2 = 0;
    unsigned char *words = read_file("../data/wordcounts.txt", &n2);
    if (words == NULL) {
        printf("cannot read ../data/wordcounts.txt\n");
        return 1;
    }
    long long f2[256];
    count(words, n2, f2);
    huff_build(&h2, f2);
    huff_codes(&h2);
    int missing = 0;
    for (int c = 0; c < 256; c++)
        missing += freq[c] > 0 && h2.len[c] == 0;
    printf("\nthe code of ../data/wordcounts.txt (each word of the corpus once, with its count)\n");
    if (missing)
        printf("lacks %d of the bytes of the corpus\n", missing);
    else
        printf("codes the corpus in %.4f bits a byte, %.2f%% more than the corpus's own code\n",
               (double)huff_bits(&h2, freq) / (double)n, 100.0 * ((double)huff_bits(&h2, freq) / (double)bits - 1));
    cfree(words);
    cfree(dec);
    cfree(enc);
    cfree(text);
    printf("\n");
    return 0;
}
