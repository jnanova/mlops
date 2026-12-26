/* bench_dedup.c: removing the duplicates of data/docs.txt, and the false-positive rate of a Bloom filter against
 * the bits it has for each element (Session 11). bench_dedup.py prints the same counts. */
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "bench.h"
#include "dedup.h"

int main(void) {
    static char buf[200000], *docs[3000];
    static unsigned char keep[3000];
    FILE *f = fopen("../data/docs.txt", "r");
    size_t n = 0, used = 0;
    while (f && n < 3000 && fgets(buf + used, (int)(sizeof buf - used), f)) {
        docs[n++] = buf + used;
        used += strlen(buf + used);
        buf[used - 1] = '\0';
    }
    if (f) fclose(f);
    long long cmp;
    double t0 = now();
    size_t kept = dedup(docs, n, keep, &cmp);
    printf("docs.txt: %zu documents, %zu kept, %zu duplicates removed, %lld text comparisons, %.0f microseconds\n\n",
           n, kept, n - kept, cmp, 1e6 * (now() - t0));

    int n_in = 10000, n_out = 100000;
    printf("Bloom filter of %d strings, tested with %d others\n", n_in, n_out);
    printf("%12s %3s %12s %12s %10s\n", "bits/string", "k", "false pos.", "predicted", "bytes");
    int bits[] = {4, 6, 8, 10, 12, 16};
    char s[32];
    for (int t = 0; t < 6; t++) {
        int k = (int)lround(bits[t] * log(2.0));       /* the best k for m/n bits a string: (m/n) ln 2 */
        Bloom b;
        bloom_init(&b, (size_t)bits[t] * n_in, k);
        /* TODO 11.13: (extension) Add in0 .. in9999, count the out<i> that test positive, print beside the formula */
        (void)s;
        bloom_free(&b);
    }
    return 0;
}
