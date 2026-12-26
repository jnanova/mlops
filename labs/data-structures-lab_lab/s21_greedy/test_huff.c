/* test_huff.c: tests of huff.c (Session 21). The random tests use the same seeds as test_huff.py and must find the
 * same totals. */
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "huff.h"
#include "labtest.h"
#include "rng.h"

static Huff h;                                  /* 12 KiB: static, not on the stack */

static void count(const unsigned char *t, size_t n, long long freq[256]) {
    for (int c = 0; c < 256; c++)
        freq[c] = 0;
    for (size_t i = 0; i < n; i++)
        freq[t[i]]++;
}

/* the codeword of byte c as a string of 0s and 1s */
static const char *word(int c) {
    static char s[65];
    for (int b = 0; b < h.len[c]; b++)
        s[b] = (char)('0' + ((h.code[c] >> (h.len[c] - 1 - b)) & 1u));
    s[h.len[c]] = '\0';
    return s;
}

/* The cost of an optimal code by another method (Exercise E5.4 of the theory course): with the leaves sorted
 * by frequency, the trees are made in increasing order of weight, so two queues replace the heap. */
static long long cost_two_queues(const long long freq[256]) {
    long long a[256], b[256], cost = 0;
    int na = 0, ia = 0, nb = 0, ib = 0;
    for (int c = 0; c < 256; c++)
        if (freq[c] > 0)
            a[na++] = freq[c];
    for (int i = 1; i < na; i++)                /* insertion sort (Session 2) */
        for (int j = i; j > 0 && a[j - 1] > a[j]; j--) {
            long long t = a[j]; a[j] = a[j - 1]; a[j - 1] = t;
        }
    while ((na - ia) + (nb - ib) > 1) {
        long long x[2];
        for (int k = 0; k < 2; k++)
            x[k] = (ib == nb || (ia < na && a[ia] <= b[ib])) ? a[ia++] : b[ib++];
        b[nb++] = x[0] + x[1];
        cost += x[0] + x[1];                    /* each merge adds one bit to every codeword below it */
    }
    return cost;
}

/* encodes and decodes t[0..n-1]: 1 if the decoded text is t and the number of bits is huff_bits */
static int round_trip(const unsigned char *t, size_t n, size_t *bits) {
    long long freq[256];
    count(t, n, freq);
    if (huff_build(&h, freq) < 0)
        return 0;
    huff_codes(&h);
    *bits = huff_bits(&h, freq);
    unsigned char *enc = cmalloc(*bits / 8 + 1), *dec = cmalloc(n + 1);
    size_t nb = huff_encode(&h, t, n, enc);
    size_t nd = huff_decode(&h, enc, nb, dec);
    int ok = nb == *bits && nd == n && memcmp(dec, t, n) == 0;
    cfree(dec);
    cfree(enc);
    return ok;
}

int main(void) {
    /* the six letters of Lecture 32: a 45, b 13, c 12, d 16, e 9, f 5 (thousands) */
    long long freq[256] = {0};
    long long lec[6] = {45, 13, 12, 16, 9, 5};
    for (int i = 0; i < 6; i++)
        freq['a' + i] = lec[i];
    CHECK_INT(huff_build(&h, freq), 0);
    CHECK_INT(h.nodes, 11);
    CHECK_INT(h.node[h.root].freq, 100);
    huff_codes(&h);
    CHECK_STR(word('a'), "0");
    CHECK_STR(word('b'), "101");
    CHECK_STR(word('c'), "100");
    CHECK_STR(word('d'), "111");
    CHECK_STR(word('e'), "1101");
    CHECK_STR(word('f'), "1100");
    CHECK_INT(huff_bits(&h, freq), 224);

    /* abracadabra; an empty text; one distinct byte; every byte once */
    size_t bits;
    CHECK(round_trip((const unsigned char *)"abracadabra", 11, &bits));
    CHECK_INT(bits, 23);
    CHECK(round_trip((const unsigned char *)"", 0, &bits));
    CHECK_INT(bits, 0);
    CHECK_INT(h.root, -1);
    CHECK(round_trip((const unsigned char *)"zzzz", 4, &bits));
    CHECK_INT(bits, 4);
    CHECK_STR(word('z'), "0");
    unsigned char all[256];
    for (int c = 0; c < 256; c++)
        all[c] = (unsigned char)c;
    CHECK(round_trip(all, 256, &bits));
    CHECK_INT(bits, 2048);
    CHECK_INT(h.len[0] + h.len[255], 16);

    /* 200 random tables of frequencies (seed 81): the Kraft sum of the codeword lengths is exactly 1 (the tree is
       full), and the cost is that of the two-queue method */
    rng_seed(81);
    int bad = 0;
    long long total = 0;
    for (int t = 0; t < 200; t++) {
        int m = 2 + (int)rng_below(40);
        for (int c = 0; c < 256; c++)
            freq[c] = 0;
        for (int i = 0; i < m; i++) {
            int c = (int)rng_below(256);        /* first the byte, then its weight: two statements fix the order */
            freq[c] += 1 + (long long)rng_below(t % 2 ? 1000 : 1u << rng_below(20));
        }
        huff_build(&h, freq);
        huff_codes(&h);
        unsigned long long kraft = 0;           /* the sum of 2^(64 - len): 2^64 is 0 in 64-bit arithmetic */
        int maxlen = 0;
        for (int c = 0; c < 256; c++)
            if (freq[c] > 0) {
                kraft += h.len[c] >= 1 && h.len[c] <= 64 ? 1ULL << (64 - h.len[c]) : 1;   /* a wrong length adds 1 */
                maxlen = h.len[c] > maxlen ? h.len[c] : maxlen;
            }
        if (kraft != 0 || (long long)huff_bits(&h, freq) != cost_two_queues(freq))
            bad++;
        total += (long long)huff_bits(&h, freq) + maxlen;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 152292013);

    /* 100 random texts (seed 82) of up to 3000 bytes from alphabets of 1 to 60 bytes, some with a skewed spread */
    rng_seed(82);
    unsigned char t[3000];
    bad = 0;
    total = 0;
    for (int k = 0; k < 100; k++) {
        size_t n = rng_below(3001);
        unsigned m = 1 + (unsigned)rng_below(60);
        for (size_t i = 0; i < n; i++)
            t[i] = (unsigned char)(k % 2 ? rng_below(m) : rng_below(1 + rng_below(m)));
        if (!round_trip(t, n, &bits))
            bad++;
        total += (long long)bits;
    }
    CHECK_INT(bad, 0);
    CHECK_INT(total, 685689);
    CHECK_INT(heap_now, 0);
    return report("test_huff");
}
