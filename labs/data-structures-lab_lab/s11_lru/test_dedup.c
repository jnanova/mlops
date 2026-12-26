/* test_dedup.c: tests of dedup.c (Session 11). */
#include <stdio.h>
#include <string.h>
#include "labtest.h"
#include "bench.h"
#include "dedup.h"

int main(void) {
    char *lines[] = {"a b", "c", "a b", "", "c", "a  b"};
    unsigned char keep[6];
    long long cmp = 0;
    CHECK_INT(dedup(lines, 6, keep, &cmp), 4);
    unsigned char want[] = {1, 1, 0, 1, 0, 1};             /* "a  b" has two spaces: a different text */
    CHECK(memcmp(keep, want, 6) == 0);
    CHECK_INT(cmp, 2);                                     /* one strcmp for each duplicate */
    CHECK_INT(dedup(lines, 0, keep, NULL), 0);

    static char buf[200000], *docs[3000];
    FILE *f = fopen("../data/docs.txt", "r");
    size_t n = 0, used = 0;
    while (f && n < 3000 && fgets(buf + used, (int)(sizeof buf - used), f)) {
        docs[n++] = buf + used;
        used += strlen(buf + used);
        buf[used - 1] = '\0';                              /* the newline */
    }
    if (f) fclose(f);
    static unsigned char k2[3000];
    CHECK_INT(n, 2000);
    CHECK_INT(dedup(docs, n, k2, NULL), 1704);             /* sort -u docs.txt | wc -l */
    CHECK_INT(heap_now, 0);

    Bloom b;
    CHECK_INT(bloom_init(&b, 8000, 6), 0);                 /* 8 bits for each of 1000 strings, 6 hash functions */
    char s[32];
    for (int i = 0; i < 1000; i++) {
        sprintf(s, "in%d", i);
        bloom_add(&b, s);
    }
    int missed = 0, fp = 0;
    for (int i = 0; i < 1000; i++) {
        sprintf(s, "in%d", i);
        missed += !bloom_test(&b, s);
    }
    for (int i = 0; i < 10000; i++) {
        sprintf(s, "out%d", i);
        fp += bloom_test(&b, s);
    }
    CHECK_INT(missed, 0);                                  /* never a false negative */
    CHECK(fp > 100 && fp < 400);                           /* about 2.2 % predicted */
    CHECK_INT(fp, 197);                                    /* the same as dedup.py */
    bloom_free(&b);
    CHECK_INT(heap_now, 0);
    return report("test_dedup");
}
